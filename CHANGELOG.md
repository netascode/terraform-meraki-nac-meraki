## 1.0.0

This is the first stable release of the module. It contains no new features compared to `0.13.0`; it marks the module as ready for production use and the start of semantic versioning, where breaking changes to the data model or module interface are only introduced in a new major version.

The module manages Meraki Dashboard configuration declaratively from YAML, through 129 `CiscoDevNet/meraki` provider resources, across:

- Organizations: administrators, policy objects, VRFs, integrations and inventory
- Networks: creation (including copying an existing network), settings, firmware, group policies, templates with inheritance and variable schemas, and device claiming and assignment
- Appliances: VLANs, ports, firewall, NAT, VPN, content filtering, security, traffic shaping and uplinks
- Switches: ports, port profiles, SmartPorts, routing, ACLs, QoS, STP and stacks
- Wireless: SSIDs, RF profiles, firewall, splash pages, Bluetooth and radio settings
- Cellular gateways and devices

Stability:

- The data model schema, validation rules and defaults are published as NaC artifacts under `nac/`, so input can be validated before deployment
- Fresh deployments and destroys no longer fail on ordering issues between devices and the network features that depend on them (NetFlow, XDR, wireless RF profiles), and the provider now retries creating device resources while a newly claimed device is not yet ready
- Model rendering is performed by the `render_meraki_model` function of the `netascode/utils` provider, and the model file no longer contains the resolved values of `!env` tags

Minimum Required Providers:

- Raise the minimum required `CiscoDevNet/meraki` provider version to `1.17.1` in `versions.tf`. `1.17.1` adds retries when creating device-scoped resources (for example `meraki_device` and `meraki_switch_port`) while a device that was just claimed into a network is not ready yet, with the timeout configurable through the new `device_not_ready_retry_timeout` provider attribute (default 15 minutes) (https://github.com/CiscoDevNet/terraform-provider-meraki/pull/341). Consumers pinned to an older provider must upgrade.

## 0.13.0

New Features:

- Add support for organization-level WAN VRF enablement — `organizations_appliance_routing_vrfs_settings_enabled` resource (`meraki_appliance_routing_vrfs_settings`) (issue #2038) (https://github.com/netascode/terraform-meraki-nac-meraki/pull/218)
- Add support for organization VRFs — `organizations_routing_vrfs` resource (`meraki_routing_vrf`) (Beta API) (issue #2040) (https://github.com/netascode/terraform-meraki-nac-meraki/pull/218)
- Add support for `vrf_name` on `networks_appliance_vlans` and `networks_appliance_single_lan` (Single LAN requires MX 26.2.1+), assigning a VLAN or the Single LAN to a VRF from `organizations_routing_vrfs` or `Default` (issue #2039) (https://github.com/netascode/terraform-meraki-nac-meraki/pull/218)
- Add support for `vrf_name` on `networks_appliance_static_routes` (issue #2085) (requires MX 26.2+) (https://github.com/netascode/terraform-meraki-nac-meraki/pull/218)
- Add support for `vrf_name` on `networks_appliance_traffic_shaping_uplink_selection` WAN and VPN uplink preference rules (issue #2041) (requires MX 26.2+) (https://github.com/netascode/terraform-meraki-nac-meraki/pull/218)
- Add support for `vrf_names` on `networks_appliance_vpn_site_to_site_vpn` hubs — `networks_appliance_vpn_site_to_site_hub_vrfs` resource (`meraki_appliance_vpn_site_to_site_hub_vrfs`) (Beta API) (issue #2043) (https://github.com/netascode/terraform-meraki-nac-meraki/pull/218)
- Add support for `nat_traversal` (`mode`, `public_ip`, `public_port`), `peer_sgt_capable` and `host_translations` on `networks_appliance_vpn_site_to_site_vpn` (Meraki API v1.76.0) (https://github.com/netascode/terraform-meraki-nac-meraki/pull/235)
- Add support for `source` (`cidr`, `port`, `vlan_id`) on custom `networks_appliance_traffic_shaping_vpn_exclusions`, and for the `major_application_rules` and `applications` rules (Beta API) (https://github.com/netascode/terraform-meraki-nac-meraki/pull/234)
- Add support for template inheritance and default template variables (requires `netascode/utils` 2.4.0 or later) (https://github.com/netascode/terraform-meraki-nac-meraki/pull/232)
- Add variable schemas (`variable_schema` of network and device templates), which declare the variables a template uses: a template with a schema may only reference the variables it declares (or those of the templates it inherits from), and the variables of all templates of a network or device are checked against the schemas before any template is rendered; strings are converted to a declared `int`, `num` or `bool`
- Add `copy_from_network_name` to networks, which creates a network as a copy of an unmanaged network of the same organization, including its firmware versions (requires provider 1.17.0, which adds `copy_from_network_id` to `meraki_network`, https://github.com/CiscoDevNet/terraform-provider-meraki/pull/325) (https://github.com/netascode/terraform-meraki-nac-meraki/pull/241)
- Add `GLOBAL` template variable, which contains the complete `meraki` section of the data model, to network and device templates (https://github.com/netascode/terraform-meraki-nac-meraki/pull/221)
- Device templates inherit the variables of their network; device variables take precedence (https://github.com/netascode/terraform-meraki-nac-meraki/pull/221)
- Write the model file to `model.yaml` by default; set `write_model_file` to `""` to disable it (https://github.com/netascode/terraform-meraki-nac-meraki/pull/221)
- Fail early with a clear error if none of `yaml_directories`, `yaml_files` or a non-empty `model` is provided (https://github.com/netascode/terraform-meraki-nac-meraki/pull/221)

Enhancements:

- Render the model (merge, defaults, network and device templates) with the `render_meraki_model` function of the `netascode/utils` provider instead of the `modules/model` submodule (https://github.com/netascode/terraform-meraki-nac-meraki/pull/221)
- Add NaC artifacts under `nac/` (manifest, schema, validation rules and test templates) (https://github.com/netascode/terraform-meraki-nac-meraki/pull/222, https://github.com/netascode/terraform-meraki-nac-meraki/pull/227)

Minimum Required Providers:

- Raise the minimum required `CiscoDevNet/meraki` provider version to `1.17.0` (required for `copy_from_network_id`, https://github.com/CiscoDevNet/terraform-provider-meraki/pull/325), and cap it below `2.0.0`, in `versions.tf`. Consumers pinned to an older provider must upgrade. (https://github.com/netascode/terraform-meraki-nac-meraki/pull/236, https://github.com/netascode/terraform-meraki-nac-meraki/pull/242)
- Require `netascode/utils` `>= 2.6.0, < 3.0.0` and `hashicorp/local` `>= 2.5.0, < 3.0.0` in `versions.tf`. Consumers pinned to an older `utils` provider must upgrade. (https://github.com/netascode/terraform-meraki-nac-meraki/pull/221, https://github.com/netascode/terraform-meraki-nac-meraki/pull/233, https://github.com/netascode/terraform-meraki-nac-meraki/pull/237)

Bug Fixes:

- Fix template variables with string values that look like numbers or booleans (e.g. `"007"`) being converted to numbers or booleans when used as a whole (e.g. `${vlan}`) (https://github.com/netascode/terraform-meraki-nac-meraki/pull/221)
- Fix the model file (`write_model_file`) containing the resolved values of `!env` tags, which may be secrets: it now contains the `!env` tags instead (https://github.com/netascode/terraform-meraki-nac-meraki/pull/221)
- Fix NetFlow configuration (`meraki_network_netflow`) failing on a fresh deployment with "This network does not support NetFlow traffic reporting" by waiting for devices to be claimed into the network (https://github.com/netascode/terraform-meraki-nac-meraki/pull/223)
- Fix destroy failing with "Cannot delete a profile with radios assigned to it" by removing devices from the network before deleting wireless RF profiles (https://github.com/netascode/terraform-meraki-nac-meraki/pull/224)
- Fix XDR networks integration (`meraki_organization_integrations_xdr_networks`) failing on a fresh deployment with "The following networks are not eligible for XDR" by waiting for devices to be claimed into the network (https://github.com/netascode/terraform-meraki-nac-meraki/pull/226)

Breaking Changes:

- Remove the `modules/model` submodule. State is migrated automatically via `moved` blocks for `local_sensitive_file.model` and `local_sensitive_file.defaults`; consumers referencing `module.meraki.module.model` directly must update their references (https://github.com/netascode/terraform-meraki-nac-meraki/pull/221)

## 0.13.0-beta.1

New Features:

- Add `GLOBAL` template variable, which contains the complete `meraki` section of the data model, to network and device templates (https://github.com/netascode/terraform-meraki-nac-meraki/pull/221)
- Device templates inherit the variables of their network; device variables take precedence (https://github.com/netascode/terraform-meraki-nac-meraki/pull/221)
- Write the model file to `model.yaml` by default; set `write_model_file` to `""` to disable it (https://github.com/netascode/terraform-meraki-nac-meraki/pull/221)
- Fail early with a clear error if none of `yaml_directories`, `yaml_files` or a non-empty `model` is provided (https://github.com/netascode/terraform-meraki-nac-meraki/pull/221)

Enhancements:

- Render the model (merge, defaults, network and device templates) with the `render_meraki_model` function of the `netascode/utils` provider instead of the `modules/model` submodule (https://github.com/netascode/terraform-meraki-nac-meraki/pull/221)
- Add NaC artifacts under `nac/` (manifest, schema, validation rules and test templates) (https://github.com/netascode/terraform-meraki-nac-meraki/pull/222, https://github.com/netascode/terraform-meraki-nac-meraki/pull/227)

Minimum Required Providers:

- Require `netascode/utils` `>= 2.2.0, < 3.0.0` and `hashicorp/local` `>= 2.5.0, < 3.0.0`, and cap `CiscoDevNet/meraki` at `>= 1.14.1, < 2.0.0` in `versions.tf`. Consumers pinned to an older `utils` provider must upgrade. (https://github.com/netascode/terraform-meraki-nac-meraki/pull/221)

Bug Fixes:

- Fix template variables with string values that look like numbers or booleans (e.g. `"007"`) being converted to numbers or booleans when used as a whole (e.g. `${vlan}`) (https://github.com/netascode/terraform-meraki-nac-meraki/pull/221)
- Fix the model file (`write_model_file`) containing the resolved values of `!env` tags, which may be secrets: it now contains the `!env` tags instead (https://github.com/netascode/terraform-meraki-nac-meraki/pull/221)
- Fix NetFlow configuration (`meraki_network_netflow`) failing on a fresh deployment with "This network does not support NetFlow traffic reporting" by waiting for devices to be claimed into the network (https://github.com/netascode/terraform-meraki-nac-meraki/pull/223)
- Fix destroy failing with "Cannot delete a profile with radios assigned to it" by removing devices from the network before deleting wireless RF profiles (https://github.com/netascode/terraform-meraki-nac-meraki/pull/224)
- Fix XDR networks integration (`meraki_organization_integrations_xdr_networks`) failing on a fresh deployment with "The following networks are not eligible for XDR" by waiting for devices to be claimed into the network (https://github.com/netascode/terraform-meraki-nac-meraki/pull/226)

Breaking Changes:

- Remove the `modules/model` submodule. State is migrated automatically via `moved` blocks for `local_sensitive_file.model` and `local_sensitive_file.defaults`; consumers referencing `module.meraki.module.model` directly must update their references (https://github.com/netascode/terraform-meraki-nac-meraki/pull/221)

## 0.12.0

New Features:

- Add support for `enabled` on `networks_appliance_static_routes` (https://github.com/netascode/terraform-meraki-nac-meraki/pull/190) (requires provider 1.14.0 (https://github.com/CiscoDevNet/terraform-provider-meraki/issues/233))
- Add support for SmartPorts — `organizations_switch_smart_port_profiles` and `organizations_switch_smart_port_automations` resources (https://github.com/netascode/terraform-meraki-nac-meraki/pull/188, https://github.com/netascode/terraform-meraki-nac-meraki/pull/212)

Minimum Required Meraki Provider:

- Raise the minimum required `CiscoDevNet/meraki` provider version to `1.14.1` in `versions.tf` (https://github.com/netascode/terraform-meraki-nac-meraki/pull/199, https://github.com/netascode/terraform-meraki-nac-meraki/pull/214). Provider fixes pulled in by `1.14.0` and `1.14.1`:
  - `1.14.1`: fix `meraki_wireless_ssid_splash_settings` image (`splash_logo`/`splash_image`/`splash_prepaid_front`) idempotency (https://github.com/netascode/terraform-meraki-nac-meraki/issues/203)
  - `1.14.1`: fix `meraki_wireless_ssid` destroy failing with named VLAN tagging enabled (https://github.com/netascode/terraform-meraki-nac-meraki/issues/204)
  - `1.14.1`: fix `meraki_switch_qos_rule` rejecting a `null` `vlan` (https://github.com/CiscoDevNet/terraform-provider-meraki/issues/263)
  - `1.14.0`: add `enabled` attribute to `meraki_appliance_static_route` (https://github.com/CiscoDevNet/terraform-provider-meraki/issues/233)
  - `1.14.0`: fix `spare_serial` handling in `meraki_appliance_warm_spare` (https://github.com/CiscoDevNet/terraform-provider-meraki/issues/256)
  - `1.14.0`: fix `port_ids` idempotency in `meraki_switch_organization_ports_profiles_automation` (https://github.com/CiscoDevNet/terraform-provider-meraki/pull/279)
  - `1.14.0`: fix `fallback_profile_id`/`fallback_profile_name` of `meraki_switch_organization_ports_profiles_automation` not being cleared via the API when removed from config (https://github.com/CiscoDevNet/terraform-provider-meraki/pull/279)

Bug Fixes:

- Fix `networks_firmware` to handle networks where the `firmwareUpgrades` `products` map is missing entries for some product types (https://github.com/netascode/terraform-meraki-nac-meraki/pull/198)

## 0.11.0

New Features:

- Add support for device-level configuration templates — `meraki.templates.devices` definitions and per-device template application via `devices.templates`/`devices.variables` (https://github.com/netascode/terraform-meraki-nac-meraki/pull/189)
- Add support for `networks_alerts_settings` resource for per-type alert configuration and filtering (https://github.com/netascode/terraform-meraki-nac-meraki/pull/167)

Bug Fixes:

- Fix `networks_alerts_settings` variable ordering to match schema (https://github.com/netascode/terraform-meraki-nac-meraki/pull/192)
- Fix `networks_firmware` to only add `devices` key when devices are actually configured (https://github.com/netascode/terraform-meraki-nac-meraki/pull/191)

## 0.10.0

New Features:

- Add support for `networks_vlan_profiles_assignments` (https://github.com/netascode/terraform-meraki-nac-meraki/pull/166)
- Add support for network firmware upgrades and downgrades — `networks_firmware` (schedule upgrades across `switch`, `switch_catalyst`, `wireless`, `appliance`, and `cellular_gateway` and configure Dashboard's automatic upgrade window / per-product next beta release opt-in), `networks_firmware_downgrade` (per-product downgrades with required `reasons`) (https://github.com/netascode/terraform-meraki-nac-meraki/pull/176)

Minimum Required Providers:

- Raise the required `netascode/utils` provider constraint to `~> 2.0` and `hashicorp/local` to `~> 2.9` in `modules/model/versions.tf`. Consumers pinned to an older `utils` provider must upgrade. (https://github.com/netascode/terraform-meraki-nac-meraki/pull/174)

Bug Fixes:

- Fix passing required lists of dicts (https://github.com/netascode/terraform-meraki-nac-meraki/pull/173)
- Fix `networks_wireless_rf_profiles` `per_ssid_settings.bands` handling (https://github.com/netascode/terraform-meraki-nac-meraki/pull/177)

## 0.9.0

New Features:

- Add support for `meraki_organization_integrations_xdr_networks` — enable/disable XDR (Extended Detection and Response) on a per-network basis with configurable `product_types` (defaults to `["appliance"]`) (https://github.com/netascode/terraform-meraki-nac-meraki/pull/169)

Minimum Required Meraki Provider:

- Raise the minimum required meraki provider version to `1.12.1` in `versions.tf` (required for the new XDR networks resource). Consumers pinned to an older provider must upgrade. (https://github.com/netascode/terraform-meraki-nac-meraki/pull/171)

Enhancements:

- Defaults updates — add `organizations.integrations.xdr_networks.product_types` default of `["appliance"]`

## 0.8.2

Minimum Required Meraki Provider:

- Raise the minimum required meraki provider version to `1.11.0` in `versions.tf`. This is required for the switch routing interface attributes added in `0.8.0` (`ipv6_static_v6_dns{1,2}`, `static_v4_dns{1,2}`, `uplink_v{4,6}` on `devices_switch_routing_interfaces` and `networks_switch_stacks_routing_interfaces`). Consumers pinned to an older provider must upgrade. (https://github.com/netascode/terraform-meraki-nac-meraki/pull/168)

## 0.8.1

Bug Fixes:

- Fix: add `depends_on` for webhook HTTP server to ensure correct creation order (https://github.com/netascode/terraform-meraki-nac-meraki/pull/164)

Release Notes:

- Include Re-release of `0.8.0` content under a new tag. The original `0.8.0` tag was created from a commit that pre-dated PR #150 (third-party VPN peer attributes + IPsec peers SLAs); although the tag was later force-updated, the Terraform Registry and CloudFront CDN cached the original (incorrect) resolution. `0.8.1` is published on the correct commit so that `terraform init` resolves cleanly without waiting for cache expiry. Users on `0.8.0` should bump to `0.8.1`.

## 0.8.0

New Features:

- Add support for webhooks — HTTP servers, payload templates, and network webhook configurations (https://github.com/netascode/terraform-meraki-nac-meraki/pull/154)
- Add policy_object and VLAN support to appliance and cellular firewall inbound/outbound rules (https://github.com/netascode/terraform-meraki-nac-meraki/pull/156)
- Add new switch routing interface parameters with first/not-first batch logic for Early Access API (https://github.com/netascode/terraform-meraki-nac-meraki/pull/160)
- Add missing third-party VPN peer attributes (`is_route_based`, `priority_in_group`, `group_active_active_tunnel`, `group_number`, `group_failover_direct_to_internet`, `sla_policy_name`) and IPsec peers SLA health-check resource with name-to-id lookup (https://github.com/netascode/terraform-meraki-nac-meraki/pull/150)

Bug Fixes:

- Fix: ensure Default VLAN profile is created before non-default profiles (https://github.com/netascode/terraform-meraki-nac-meraki/pull/161)
- Fix: add required `name` attribute to adaptive policy group `policy_objects` (https://github.com/netascode/terraform-meraki-nac-meraki/pull/159)
- Fix: add missing `depends_on` for `meraki_appliance_traffic_shaping_vpn_exclusions` (https://github.com/netascode/terraform-meraki-nac-meraki/pull/158)

## 0.7.1

New Features:

- Add support for module-based `port_id` format (`slot_module_port`) for modular switch ports (https://github.com/netascode/terraform-meraki-nac-meraki/pull/151)

Enhancements:

- Comprehensive defaults updates — add API-validated default values for wireless settings, SSIDs, appliance settings, switch settings, network settings, SNMP, cellular gateway, and organization login security

## 0.7.0

New Features:

- Add support for network appliance cellular firewall rules (https://github.com/netascode/terraform-meraki-nac-meraki/pull/135)
- Add support for network appliance inbound cellular firewall rules (https://github.com/netascode/terraform-meraki-nac-meraki/pull/145)
- Add support for organization authentication radius servers (https://github.com/netascode/terraform-meraki-nac-meraki/pull/138)
- Add `lan_ip` to device management interface — `wan1` picks values from either `wan1` or `lan_ip` (https://github.com/netascode/terraform-meraki-nac-meraki/pull/134)
- Add unmanaged organization policy objects (https://github.com/netascode/terraform-meraki-nac-meraki/pull/144)
- Add template rendering support for standard templates (https://github.com/netascode/terraform-meraki-nac-meraki/pull/132)

Bug Fixes:

- Fix appliance RF profile `per_ssid_settings` SSID numbering — use 1-4 instead of 0-3 to match Meraki API (https://github.com/netascode/terraform-meraki-nac-meraki/pull/149)
- Fix `network_ids` reference after concurrent merge (https://github.com/netascode/terraform-meraki-nac-meraki/pull/146)
- Fix `meraki_wireless_network_bluetooth_settings` dependency (https://github.com/netascode/terraform-meraki-nac-meraki/pull/137)

Enhancements:

- Re-enable IPv6 support on `meraki_appliance_single_lan` and `meraki_appliance_vlan` (https://github.com/netascode/terraform-meraki-nac-meraki/pull/139)
- Bump `hashicorp/setup-terraform` from 3 to 4 in CI (https://github.com/netascode/terraform-meraki-nac-meraki/pull/140)

## 0.6.0

Breaking Changes:

- Empty lists of maps now clear configurations instead of being converted to null (https://github.com/netascode/terraform-meraki-nac-meraki/pull/124)
  - Allows users to explicitly clear lists that would otherwise keep old values
  - Affects firewall rules, NAT rules, security malware settings, and other list-based configurations

New Features:

- Add `meraki_network_netflow` resource for network netflow configuration


## 0.5.1

Bug Fixes:

- Fix `neighbors[]` paths in appliance VPN BGP configuration
- Fix defaults path for `organizations_policy_objects`
- Fix defaults path for `networks_appliance_security_intrusion`
- Fix `band_steering` path for `networks_wireless_rf_profiles` (missed during schema 1.56 changes)
- Fix `named_vlans_pool_dhcp_monitoring` path for `networks_wireless_settings` (missed during schema 1.56 changes)
- Fix `local_radius` path for `networks_wireless_ssids` (missed during schema 1.56 changes)
- Fix checks for non-flattened firewall rule resources
- Don't create `networks_appliance_vlans_dhcp` if no fields specified (https://github.com/netascode/terraform-meraki-nac-meraki/pull/117)

Enhancements:

- Reduce differences with generated modules for better maintainability (https://github.com/netascode/terraform-meraki-nac-meraki/pull/123)
  - Unify `try()` usage in loops for `networks_switch_stp`
  - Standardize loop variable names across resources
  - Reorder fields in `meraki_appliance` for consistency
  - Unify loop formatting in `organizations_admins`
  - Unify `for_each` variable naming conventions
  - Unify `depends_on` formatting
  - Remove redundant `depends_on` declarations
  - Unify checks for flattened rules resources in `meraki_appliance`
- Move PUT-only attributes from `networks_appliance_vlans` to `networks_appliance_vlans_dhcp` (https://github.com/netascode/terraform-meraki-nac-meraki/pull/115)
- Update provider version to `CiscoDevNet/meraki` 1.8.0 (https://github.com/netascode/terraform-meraki-nac-meraki/pull/125)

Breaking Changes:

- Remove ipv6_enabled and ipv6_prefix_assignments from meraki_appliance_single_lan and meraki_appliance_vlan (https://github.com/netascode/terraform-meraki-nac-meraki/issues/104)

## 0.5.0

New features:
-  Add support for unmanaged networks (https://github.com/netascode/terraform-meraki-nac-meraki/pull/87)

## 0.4.0

Breaking Changes:

- `networks_wireless_ssids_schedules` renamed to `networks_wireless_ssids_unavailability_schedules` (https://github.com/netascode/terraform-meraki-nac-meraki/pull/96)
- Port configuration refactoring to support ranges instead of individual ports (https://github.com/netascode/terraform-meraki-nac-meraki/pull/78)
  - Switch from `port_id` to `port_id_ranges` for appliance ports
  - Switch from `port_id` to `port_id_ranges` for switch ports
  - Enables action batches for port configurations

New Features:

- Add `networks_wireless_ssids_firewall_l7_firewall_rules` resource for Layer 7 wireless firewall rules (https://github.com/netascode/terraform-meraki-nac-meraki/pull/77)

Enhancements:

- Improved dependency management for switch ports and appliance ports (https://github.com/netascode/terraform-meraki-nac-meraki/pull/85, https://github.com/netascode/terraform-meraki-nac-meraki/pull/86)
- Map device names to serials for `stp_bridge_priority` configuration (https://github.com/netascode/terraform-meraki-nac-meraki/pull/91)
- Add support for port ranges in switch and appliance port configurations (https://github.com/netascode/terraform-meraki-nac-meraki/pull/78)
  - Optimized logic to build single list for all ports per switch/appliance
  - Supports batch operations for improved performance
- Map `group_policy_id` from `group_policy_name` for wireless and appliance configurations (https://github.com/netascode/terraform-meraki-nac-meraki/pull/111)

## 0.3.4

Enhancements:

- `networks_appliance_firewall_inbound_firewall_rules` and `networks_appliance_firewall_l3_firewall_rules`
  - Added VLAN dependencies to ensure proper resource ordering (https://github.com/netascode/terraform-meraki-nac-meraki/pull/94)
- `organizations_networks`
    - Some hardcoded defaults were missed when refactoring defaults handling in #47. https://github.com/netascode/terraform-meraki-nac-meraki/pull/101
    - Added `networks` `product_types` values to defaults file

Breaking Changes:

- Reverted device-claim batching functionality (https://github.com/netascode/terraform-meraki-nac-meraki/pull/95)
  - Removed the added defaults

## 0.3.3

Enhancements:

- Defaults updates and configuration improvements

## 0.3.2

Enhancements:

Add support for dhcp_relay_server_ips in networks_appliance_vlans_settings

## 0.3.1

Enhancements:

- `devices_switch_ports`
    - Added dependancy on Adaptive Policy Org Networks to fix issue with ports assigning adaptive policy prior to creation of the policy. (https://github.com/netascode/terraform-meraki-nac-meraki/pull/79)

- `organizations_adaptive_policy_settings_enabled_networks`
    - Added dependancy on device claim, to ensure at least one appliance is claimed and in place prior to adding adaptive policy settings to enabled networks. (https://github.com/netascode/terraform-meraki-nac-meraki/pull/79)


## 0.3.0

Features:

- Support Unmanaged Organizations (https://github.com/netascode/terraform-meraki-nac-meraki/pull/48)
- Add Support for Templates (https://github.com/netascode/terraform-meraki-nac-meraki/pull/46, https://github.com/netascode/terraform-meraki-nac-meraki/pull/62)

Add Resources:

- `networks_appliance_connectivity_monitoring_destinations`
- `organizations_appliance_security_intrusion_allowed_rules`
- `devices_appliance_radio_settings`
- `networks_appliance_rf_profiles`
- `networks_appliance_sdwan_internet_policies`
- `networks_appliance_ssids`
- `networks_appliance_static_routes`
- `networks_appliance_traffic_shaping`
- `networks_appliance_traffic_shaping_custom_performance_classes`
- `networks_appliance_traffic_shaping_rules`
- `networks_appliance_traffic_shaping_uplink_bandwidth_limits`
- `networks_appliance_traffic_shaping_uplink_selection`
- `networks_appliance_traffic_shaping_vpn_exclusions`
- `networks_cellular_gateway_connectivity_monitoring_destinations`
- `networks_cellular_gateway_dhcp`
- `devices_cellular_gateway_lan`
- `devices_cellular_gateway_port_forwarding_rules`
- `networks_cellular_gateway_subnet_pool`
- `networks_cellular_gateway_uplink_bandwidth_limits`
- `devices_cellular_sims`
- `organizations_early_access_features_opt_ins`

Enhancements:

- `networks_appliance_firewall_l7_firewall_rules`
    - Added value_countries
- `networks_wireless_rf_profiles`
    - Fixed error if `per_ssid_settings` is missing
- `devices_switch_ports` 
    - Fix access policy name mapping device switch port to policy number
- `organizations_appliance_third_party_vpn_peers`
    - Add missing public_hostname and ipsec_policies_preset (https://github.com/netascode/terraform-meraki-nac-meraki/pull/56/commits/4ec3fb61963f34038949dfec439acd2a1b486b03)
- `networks_appliance_vpn_site_to_site_vpn` 
    - Add missing subnet_nat_is_allowed field (https://github.com/netascode/terraform-meraki-nac-meraki/pull/56/commits/43d3e6a00e917a3d0b3084e4fcb6b87e73a5ebe2)
- `networks_appliance_vlans_settings`
   - Create the resource if anything under appliance is configured (https://github.com/netascode/terraform-meraki-nac-meraki/pull/56/commits/d1a6b220dca2e092c2bdef88d981ac654c7b4a67)

Breaking Changes:

- `organizations_inventory` Use "serials" instead of `devices` (https://github.com/netascode/terraform-meraki-nac-meraki/commit/b3eca5bf802d9310ee9aa81955a0b1aec4433f8f)

- Update for schema 1.56

    (https://github.com/netascode/terraform-meraki-nac-meraki/pull/41, https://github.com/netascode/terraform-meraki-nac-meraki/pull/43, https://github.com/netascode/terraform-meraki-nac-meraki/pull/44)

- Refactor resource keys, names and apply defaults consistently

     (https://github.com/netascode/terraform-meraki-nac-meraki/pull/47, https://github.com/netascode/terraform-meraki-nac-meraki/pull/53, https://github.com/netascode/terraform-meraki-nac-meraki/pull/52)


## 0.1.0

- Initial release
