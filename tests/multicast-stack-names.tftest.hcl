mock_provider "meraki" {}

variables {
  yaml_files       = ["tests/fixtures/multicast-stack-names.yaml"]
  write_model_file = ""
}

run "new_managed_stack" {
  command = plan

  assert {
    condition = (
      meraki_switch_routing_multicast.networks_switch_routing_multicast["example.test/example/stacked"].default_settings_igmp_snooping_enabled &&
      !meraki_switch_routing_multicast.networks_switch_routing_multicast["example.test/example/stacked"].overrides[0].igmp_snooping_enabled
    )
    error_message = "The new-stack plan must keep the network default on and the stack override off."
  }

  assert {
    condition     = length(local_sensitive_file.model) == 0 && length(local_sensitive_file.defaults) == 0
    error_message = "Empty write paths must not plan local model or defaults files."
  }
}

run "known_managed_stack" {
  command = plan

  override_resource {
    target          = meraki_switch_stack.networks_switch_stacks["example.test/example/stacked/core"]
    override_during = plan
    values          = { id = "200" }
  }

  assert {
    condition = (
      tolist(meraki_switch_routing_multicast.networks_switch_routing_multicast["example.test/example/stacked"].overrides[0].stacks) == tolist(["100", "200"]) &&
      tolist(meraki_switch_routing_multicast.networks_switch_routing_multicast["example.test/example/stacked"].overrides[1].switches) == tolist(["QAAA-AAAA-0003"]) &&
      meraki_switch_routing_multicast.networks_switch_routing_multicast["example.test/example/defaults-only"].overrides == null
    )
    error_message = "Multicast must preserve literal IDs and standalone serials alongside the resolved stack ID, without adding overrides to other networks."
  }
}

run "duplicate_effective_id" {
  command = plan

  override_resource {
    target          = meraki_switch_stack.networks_switch_stacks["example.test/example/stacked/core"]
    override_during = plan
    values          = { id = "100" }
  }

  expect_failures = [
    meraki_switch_routing_multicast.networks_switch_routing_multicast["example.test/example/stacked"],
  ]
}
