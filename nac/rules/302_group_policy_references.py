from nac_validate import RuleBase, Violation


class Rule(RuleBase):
    id = "302"
    description = "Verify group policy references point to defined group policies"
    severity = "HIGH"

    title = "UNDEFINED GROUP POLICY"
    affected_items_label = "References to undefined group policies"
    explanation = """\
Appliance VLANs, identity PSKs and SSID device type policies reference a
group policy of their network by name. A name that matches no group policy
of the network is silently ignored: the deployment succeeds, but no group
policy is applied."""
    recommendation = """\
Define the group policy in the same network, or fix the name:

  meraki:
    domains:
      - name: EMEA
        organizations:
          - name: Org1
            networks:
              - name: Branch1
                group_policies:
                  - name: Guests
                appliance:
                  vlans:
                    - vlan_id: 20
                      name: Guest
                      group_policy_name: Guests"""

    @staticmethod
    def _references(network):
        """Yield (relative path, group policy name) of all references."""
        for vlan in (network.get("appliance") or {}).get("vlans") or []:
            if vlan.get("group_policy_name") is not None:
                yield (
                    f"appliance.vlans[vlan_id={vlan.get('vlan_id')}].group_policy_name",
                    vlan["group_policy_name"],
                )
        for ssid in (network.get("wireless") or {}).get("ssids") or []:
            ssid_path = f"wireless.ssids[name={ssid.get('name')}]"
            for psk in ssid.get("identity_psks") or []:
                if psk.get("group_policy_name") is not None:
                    yield (
                        f"{ssid_path}.identity_psks[name={psk.get('name')}].group_policy_name",
                        psk["group_policy_name"],
                    )
            device_type = ssid.get("device_type_group_policies") or {}
            for policy in device_type.get("device_type_policies") or []:
                if policy.get("group_policy_name") is not None:
                    yield (
                        f"{ssid_path}.device_type_group_policies"
                        f".device_type_policies[device_type={policy.get('device_type')}]"
                        ".group_policy_name",
                        policy["group_policy_name"],
                    )

    @staticmethod
    def _group_policies(configuration):
        return {
            str(policy["name"])
            for policy in configuration.get("group_policies") or []
            if policy.get("name") is not None
        }

    @staticmethod
    def _names(value):
        """Return *value* as a list of unique template names (first occurrence
        wins), or None if it is not a list of non-empty strings."""
        if value is None:
            return []
        if not isinstance(value, list) or not all(
            isinstance(name, str) and name for name in value
        ):
            return None
        return list(dict.fromkeys(value))

    @staticmethod
    def _c3_merge(seqs):
        """Merge precedence lists (highest precedence first) preserving the
        order of every list (C3 linearization), or return None."""
        seqs = [list(seq) for seq in seqs if seq]
        result = []
        while seqs:
            for seq in seqs:
                head = seq[0]
                if not any(head in other[1:] for other in seqs):
                    break
            else:
                return None
            result.append(head)
            seqs = [seq[1:] if seq[0] == head else seq for seq in seqs]
            seqs = [seq for seq in seqs if seq]
        return result

    @classmethod
    def _expand(cls, templates, names):
        """Return the names of the templates applied for *names* in application
        order, including inherited ones, as the renderer does (later templates
        take precedence, parents are applied first, C3 linearization). Return
        None if rendering fails: for an unknown template, an invalid
        `templates` attribute, an inheritance cycle or an inconsistent order."""
        precedence = {}

        def linearize(names, stack):
            names = cls._names(names)
            if names is None:
                return None
            seqs = []
            for name in reversed(names):
                seq = precedence_of(name, stack)
                if seq is None:
                    return None
                seqs.append(seq)
            return cls._c3_merge([*seqs, list(reversed(names))])

        def precedence_of(name, stack):
            if name in precedence:
                return precedence[name]
            if name in stack or name not in templates:
                return None
            parents = linearize(templates[name].get("templates"), (*stack, name))
            if parents is None:
                return None
            precedence[name] = [name, *parents]
            return precedence[name]

        merged = linearize(names, ())
        return None if merged is None else list(reversed(merged))

    @classmethod
    def match(cls, inventory):
        meraki = inventory.get("meraki") or {}
        # Rendering applies the templates and drops the `templates` section,
        # but keeps each network's `templates` list: without the section,
        # the networks are already complete.
        rendered = "templates" not in meraki
        templates = {}
        for template in (meraki.get("templates") or {}).get("networks") or []:
            if isinstance(template, dict):
                # The first definition of a name wins, as when rendered
                templates.setdefault(template.get("name"), template)

        violations = []
        reported = set()
        for domain in meraki.get("domains") or []:
            for organization in domain.get("organizations") or []:
                for network in organization.get("networks") or []:
                    context = {
                        "domain": domain.get("name"),
                        "organization": organization.get("name"),
                        "network": network.get("name"),
                    }
                    network_path = (
                        f"meraki.domains[name={context['domain']}]"
                        f".organizations[name={context['organization']}]"
                        f".networks[name={context['network']}]"
                    )
                    template_names = cls._expand(
                        templates, None if rendered else network.get("templates")
                    )
                    # File templates are only known once rendered
                    if template_names is None or any(
                        templates[name].get("type") != "model"
                        for name in template_names
                    ):
                        continue

                    # The network and its model templates (incl. inherited ones)
                    # are merged when rendered, so a reference may point to a
                    # group policy of either
                    sources = [(network_path, {}, network)] + [
                        (
                            f"meraki.templates.networks[name={name}].configuration",
                            {"template": name},
                            templates[name].get("configuration") or {},
                        )
                        for name in template_names
                    ]
                    defined = set()
                    for _, _, configuration in sources:
                        defined |= cls._group_policies(configuration)
                    # Template variables are resolved when the templates are rendered
                    if any("${" in name for name in defined):
                        continue

                    for path, extra, configuration in sources:
                        for relative_path, name in cls._references(configuration):
                            name = str(name)
                            if name in defined or "${" in name:
                                continue
                            key = (f"{path}.{relative_path}", name)
                            if extra and key in reported:
                                continue
                            reported.add(key)
                            violations.append(
                                Violation(
                                    message=f"group policy '{name}' is not defined in the network",
                                    path=key[0],
                                    details={
                                        **context,
                                        **extra,
                                        "group_policy": name,
                                    },
                                )
                            )
        return violations
