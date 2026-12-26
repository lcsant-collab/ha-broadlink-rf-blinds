<img src="custom_components/broadlink_rf_blinds/brand/icon.png" width="72" alt="RF Blinds">

# BroadLink RF Blinds

[Português do Brasil](README.pt-BR.md) · [Home Assistant Broadlink](https://www.home-assistant.io/integrations/broadlink/) · [HACS](https://www.hacs.xyz/docs/faq/custom_repositories/)

An unofficial, local Home Assistant integration for timed RF blinds. Each channel creates one cover and two reference buttons. Set a percentage, open, close or stop. No extra account, cloud service or radio codes in this repository.

**Position is an estimate.** A successful service call does not confirm movement. Use motors with working limit switches, keep the area clear and have a physical stop control ready. If radio delivery, HA or power fails, the motor may continue to the end stop. Never use this for safety-critical equipment.

## Start without calibration

Leave both travel times blank for open, close and stop. In this mode position becomes unknown after sending, with no automatic stop or motion tracking. Stop before reversing. Use **Reconfigure** later for percentages.

![Fictional example](docs/demo.svg)

- [Dashboard example](docs/dashboard.yaml) and [optional calibration assistant](docs/calibration.html). All example data is fictional. Download the HTML and open locally to calculate medians without operating motors.
- Use Helpers → Group → Cover group for shared open and close commands. Test channels separately. Stagger partial moves.
- Each **Vacation lock** blocks new moves including manual HA requests. Keep this entity enabled. Stop remains available. Locking does not stop a moving blind. The schedule helper only affects that schedule.
- Optional recovery saves an idle estimate on clean shutdown only. After interruptions check the position and set a reference. Motion never resumes automatically. Integration diagnostics contain just four Boolean flags.

## Install

1. Use Home Assistant 2026.12 or later. Configure a compatible RF transmitter in the built-in Broadlink integration. Verify the remote entity is on. IR-only models cannot transmit RF.
2. Copy the URL of this GitHub repository. In HACS open the three-dot menu → Custom repositories → paste the URL → Integration → Add. Find **BroadLink RF Blinds**, download and restart Home Assistant. This is a custom repository, not a default HACS listing.
3. For manual installation, copy only `custom_components/broadlink_rf_blinds` into your configuration's `custom_components` directory and restart.
4. In Settings → Devices & services → Add integration choose **BroadLink RF Blinds**. Repeat for each channel. Use the entry's Reconfigure action while idle to edit settings.

## Teach the remote first

In Developer Tools → Actions, use the following example with your own remote. Follow the Broadlink prompts, then repeat for `down` and `stop`. Test each direction and stop independently with the built-in integration. Use separate learned device names for different channels. Do not paste base64 signals.

```yaml
action: remote.learn_command
target:
  entity_id: remote.example
data:
  device: blind_a
  command: up
  command_type: rf
```

Enter a display name, remote, learned device (here `blind_a`) and the three exact command names. For percentage control, measure full travel in each direction three times and enter the median in seconds. Start with zero compensation. Measure how long the motor continues after stop and adjust in small steps.

## Operation

- 0% means closed, 100% open. By default at startup or after reconfiguration the position is unknown. After visually checking an endpoint press **Mark closed** or **Mark open**. Neither sends RF. Alternatively complete a full travel. Resynchronize after using a physical remote.
- With calibration, a full move sends one direction and waits the configured full travel, even when starting midway. The motor stops at its own limit. Partial travel uses the fraction of the full time minus the stop compensation. From 0% to 50% with 20 s rise and 0.4 s compensation, stop is sent after about 9.6 s. Commands shorter than 0.25 s are rejected. Fabric roll and radio latency affect accuracy.
- Stop before changing target. Repeated identical targets during motion are ignored. Radio calls are serialized per remote. For precise partial moves, stagger channels by a full travel time. A delayed stop can overshoot.
- When a send fails, the estimate becomes unknown, `command_failed` becomes true and the `broadlink_rf_blinds_error` event includes `entity_id` and `operation`. Check the motor first. Then verify remote availability and command spelling. RF loss can go undetected.
- The optional [schedule blueprint](blueprints/schedule.yaml) is separate from the HACS download. Copy it to `config/blueprints/automation/rf_blinds/schedule.yaml`, reload automations and create one automation per time. Select covers and a vacation toggle helper. Only an explicit off permits a scheduled run. Manual commands remain available. Missed schedules are not replayed. Use separate schedules for overlapping partial moves.

## Privacy and testing

Commands stay in Home Assistant. No analytics. Share only redacted diagnostics. Never upload your configuration, radio signals, backup, serial numbers, screenshots or network details. [Test and release notes](TESTING.md).
