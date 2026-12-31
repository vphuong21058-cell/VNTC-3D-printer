# Filament needed: home PETG and ordered ABS

Weights are calculated in a slicer, not weighed.

There are two PETG settings, both with 0.2 mm layers. The last column of each PETG table says which one to use.
- **Strong:** 4 walls, 5 top and bottom layers, 40 % infill. For parts that carry load or hold screw threads.
- **Light:** 3 walls, 4 top and bottom layers, 15 % infill. For covers, boxes, guides, rollers and trims. For the Voron covers this is lighter than Voron's own advice, and it is my choice.

The ABS weights use the Strong setting. Voron weights use the figures in voron-printed-parts. Supports, purging and failed prints are not included: buy about 15 % more PETG.

| Group | Stage | Pieces | Grams |
|---|---|---|---|
| Order in ABS | 1 Printer with 4 tools | 79 | 896 |
| Order in ABS | 6 Tools 5 and 6 | 6 | 50 |
| Print at home in PETG | 1 Printer with 4 tools | 112 | 1100 |
| Print at home in PETG | 2 Rack | 67 | 768 |
| Print at home in PETG | 3 Chute | 7 | 188 |
| Print at home in PETG | 5 Dryer | 21 | 209 |
| Print at home in PETG | 6 Tools 5 and 6 | 11 | 145 |
| **PETG total** | | 218 | **2410** |
| Extras, only if you want them | USB ports 35 g, air filter 37 g | 2 | 72 |
| **ABS total** | | 85 | **946** |

ABS cost at 750 VND per gram: stage 1 about 670,000 VND. Tools 5 and 6 are about 50 g, which is under 100 g, so the shop may count a higher price per gram. The shop weighs the real prints, so ask it for a quote and tell it the Strong setting. If it prints solid, stage 1 can reach about 1,110 g and 830,000 VND.

The four toolhead parts 401 to 404 are the slimmer versions of 29 December 2026. The originals are in hardware/slim-head/original.

The quick dock replaces YUDX part 412 since 29 December 2026: one knob holds it, see hardware/quick-docks. Print the dock with its front face down, as the file lies, with supports only in the two small gaps at the feet, and the block with its two screw recesses down, as the files lie.

Wait with the screen back frame, front frame and spacers (folder wait-for-the-screen) until the touchscreen is there and measured.

Measure the socket end of your USB extension cable before you print the USB mount: its pockets are made for 18.6 x 11 x 40 mm. Print it standing on its long edge as the file lies, with a brim. The mount is an extra since 30 December 2026. Wait with the camera housing until you have measured the camera (hole spacing and lens height). Print it with its front plate down, as the file lies, with supports inside. Cable clips: print the lilac clip with 100 % infill, because its small foot carries the load. The dock has VNTC I engraved and honeycomb vents in its front.

The dryer funnels now carry the TPU hand wheel, see hardware/tpu-feed. Print the funnels base down, the wheel with its outer face down and the lever on its flat end, as the files lie, without supports.

The vntc_ parts are the trims on the top edges of the polycarbonate sheets. Print them flat side down, without supports.

Stage 1 comes first. Stages 2 to 6 can wait. Parts near the heat must be reprinted in ASA before you raise the chamber above 45 C.
Voron itself accepts PETG only for skirts and panel clips. Hinges, handles and electronics brackets in PETG are Claude's choice. Which YUDX part goes in which plastic is also Claude's choice.
Someone qualified should check the parts before you rely on them.

## Colors
Two PETG colors and black ABS give the printer one look. The total is still three 1 kg spools: **two black** (1640 g) and **one green** (770 g). With 15 % for waste that is about 1890 g and 890 g, so black is nearly full: print a hidden part in green if you run short. The Color column in filament-weights.csv says which part gets which color.
- **Green:** the trims around the hood, all knobs, the TPU wheel and lever, the rollers, saddles, trays and guides inside the rack, the chute, and the hidden brackets in the electronics bay.
- **Black:** everything else you can see. Ask the print shop for black ABS too, and check that it costs the same.

Any green close to #1FBF63 matches the logo.

## Print at home in PETG

### Stage 1 Printer with 4 tools
| File | Copies | Grams each | Grams total | Settings |
|---|---|---|---|---|
| voron_Octopus_bracket_set_QTY1.stl | 1 | 9.6 | 9.6 | Strong |
| voron_PSU_stabilizer_50mm_QTY1.stl | 1 | 4.7 | 4.7 | Strong |
| voron_belt_guard_a_QTY2.stl | 2 | 5.4 | 10.8 | Light |
| voron_belt_guard_b_QTY2.stl | 2 | 5.4 | 10.8 | Light |
| voron_bottom_panel_clip_QTY4.stl | 4 | 4.0 | 16.0 | Strong |
| voron_bottom_panel_hinge_QTY2.stl | 2 | 5.0 | 10.0 | Strong |
| voron_corner_panel_clip_4mm_QTY8.stl | 8 | 3.5 | 28.0 | Strong |
| voron_deck_support_3mm_QTY8.stl | 8 | 1.4 | 11.2 | Strong |
| voron_door_hinge_QTY6.stl | 6 | 6.3 | 37.8 | Strong |
| voron_fan_grill_a_QTY2.stl | 2 | 6.0 | 12.0 | Light |
| voron_fan_grill_b_QTY2.stl | 2 | 6.0 | 12.0 | Light |
| voron_fan_grill_retainer_QTY2.stl | 2 | 4.1 | 8.2 | Light |
| voron_front_skirt_a_250_QTY1.stl | 1 | 25.1 | 25.1 | Light |
| voron_front_skirt_b_250_QTY1.stl | 1 | 25.1 | 25.1 | Light |
| voron_handle_a_QTY2.stl | 2 | 5.0 | 10.0 | Strong |
| voron_handle_b_QTY2.stl | 2 | 5.0 | 10.0 | Strong |
| voron_keystone_blank_insert_QTY1.stl | 1 | 2.9 | 2.9 | Strong |
| voron_keystone_panel_QTY1.stl | 1 | 35.7 | 35.7 | Light |
| voron_latch_QTY2.stl | 2 | 4.4 | 8.8 | Strong |
| voron_lrs_200_psu_bracket_QTY2.stl | 2 | 9.4 | 18.8 | Strong |
| voron_midspan_panel_clip_4mm_QTY7.stl | 7 | 2.3 | 16.1 | Strong |
| voron_pcb_din_clip_QTY3.stl | 3 | 6.9 | 20.7 | Strong |
| voron_power_inlet_IECGS_1mm_QTY1.stl | 1 | 44.8 | 44.8 | Strong |
| voron_rear_center_skirt_250_QTY1.stl | 1 | 30.2 | 30.2 | Light |
| voron_side_fan_support_QTY2.stl | 2 | 31.3 | 62.6 | Light |
| voron_side_skirt_a_250_QTY2.stl | 2 | 22.2 | 44.4 | Light |
| voron_side_skirt_b_250_QTY2.stl | 2 | 22.2 | 44.4 | Light |
| voron_wago_221-415_mount_3by5_QTY1.stl | 1 | 12.2 | 12.2 | Strong |
| voron_z_belt_cover_a_QTY2.stl | 2 | 6.8 | 13.6 | Light |
| voron_z_belt_cover_b_QTY2.stl | 2 | 6.8 | 13.6 | Light |
| yudx_401_carriage_mount_slim_QTY1.stl | 1 | 60.4 | 60.4 | Strong |
| yudx_402_front_cover_slim_QTY1.stl | 1 | 18.8 | 18.8 | Strong |
| yudx_403_back_cover_slim_QTY1.stl | 1 | 9.5 | 9.5 | Strong |
| yudx_405_hotend_fan_mount_QTY1.stl | 1 | 7.3 | 7.3 | Strong |
| yudx_406_extruder_housing_QTY1.stl | 1 | 24.2 | 24.2 | Strong |
| yudx_407_gear_spacer_QTY1.stl | 1 | 3.1 | 3.1 | Strong |
| yudx_408_gear_spacer_mirror_QTY1.stl | 1 | 3.1 | 3.1 | Strong |
| yudx_409_rack_spacer_QTY1.stl | 1 | 2.4 | 2.4 | Strong |
| yudx_411_tool_back_QTY4.stl | 4 | 4.0 | 16.0 | Strong |
| yudx_412_quick_dock_QTY4.stl | 4 | 51.3 | 205.2 | Strong |
| upgrade_dock_block_QTY4.stl | 4 | 2.3 | 9.2 | Strong |
| upgrade_dock_knob_QTY4.stl | 4 | 1.2 | 4.8 | Strong |
| upgrade_cable_clip_QTY6.stl | 6 | 0.6 | 3.6 | Strong |
| upgrade_cable_box_QTY1.stl | 1 | 61.6 | 61.6 | Light |
| upgrade_cable_box_lid_QTY1.stl | 1 | 21.3 | 21.3 | Light |
| upgrade_tube_holder_QTY4.stl | 4 | 4.2 | 16.8 | Strong |
| upgrade_stage1_tube_guide_QTY1.stl | 1 | 22.8 | 22.8 | Light |

### Stage 2 Rack
| File | Copies | Grams each | Grams total | Settings |
|---|---|---|---|---|
| vntc_trim_front_QTY2.stl | 2 | 10.9 | 21.8 | Light |
| vntc_trim_side_QTY4.stl | 4 | 13.1 | 52.4 | Light |
| vntc_trim_back_QTY2.stl | 2 | 11.7 | 23.4 | Light |
| upgrade_desiccant_tray_QTY2.stl | 2 | 34.9 | 69.8 | Light |
| upgrade_dryer_passage_QTY1.stl | 1 | 9.4 | 9.4 | Strong |
| upgrade_filament_passage_QTY6.stl | 6 | 7.4 | 44.4 | Strong |
| upgrade_hinge_base_QTY2.stl | 2 | 24.8 | 49.6 | Strong |
| upgrade_hinge_leaf_QTY2.stl | 2 | 10.9 | 21.8 | Strong |
| upgrade_lid_handle_QTY1.stl | 1 | 29.3 | 29.3 | Light |
| upgrade_loading_guide_QTY3.stl | 3 | 28.4 | 85.2 | Light |
| upgrade_roller_saddle_QTY4.stl | 4 | 14.2 | 56.8 | Strong |
| upgrade_screen_bracket_QTY1.stl | 1 | 20.4 | 20.4 | Strong |
| upgrade_screen_back_frame_QTY1.stl | 1 | 26.7 | 26.7 | Strong |
| upgrade_screen_front_frame_QTY1.stl | 1 | 21.0 | 21.0 | Light |
| upgrade_screen_spacer_QTY4.stl | 4 | 0.4 | 1.6 | Strong |
| upgrade_screen_knob_QTY1.stl | 1 | 3.5 | 3.5 | Strong |
| upgrade_camera_housing_QTY1.stl | 1 | 74.1 | 74.1 | Light |
| upgrade_camera_cover_QTY1.stl | 1 | 17.8 | 17.8 | Light |
| upgrade_front_cable_tray_QTY3.stl | 3 | 12.9 | 38.7 | Light |
| upgrade_cable_clip_QTY7.stl | 7 | 0.6 | 4.2 | Strong |
| upgrade_cable_pad_QTY4.stl | 4 | 1.8 | 7.2 | Strong |
| upgrade_cable_bushing_QTY1.stl | 1 | 0.9 | 0.9 | Strong |
| upgrade_spool_roller_QTY12.stl | 12 | 6.5 | 78.0 | Light |
| upgrade_tpu_passage_QTY1.stl | 1 | 9.5 | 9.5 | Strong |

### Stage 3 Chute
| File | Copies | Grams each | Grams total | Settings |
|---|---|---|---|---|
| upgrade_chute_QTY1.stl | 1 | 25.0 | 25.0 | Light |
| upgrade_nozzle_switch_holder_QTY1.stl | 1 | 14.0 | 14.0 | Strong |
| upgrade_nozzle_switch_arm_QTY1.stl | 1 | 1.4 | 1.4 | Strong |
| upgrade_purge_base_QTY1.stl | 1 | 27.3 | 27.3 | Light |
| upgrade_purge_flap_clamp_QTY1.stl | 1 | 0.7 | 0.7 | Light |
| upgrade_waste_bin_QTY1.stl | 1 | 46.1 | 46.1 | Light |
| upgrade_waste_bin_rail_QTY1.stl | 1 | 73.7 | 73.7 | Light |

### Stage 5 Dryer
| File | Copies | Grams each | Grams total | Settings |
|---|---|---|---|---|
| vntc_trim_box_side_QTY2.stl | 2 | 10.1 | 20.2 | Light |
| vntc_trim_box_end_QTY2.stl | 2 | 7.8 | 15.6 | Light |
| upgrade_dryer_handle_QTY1.stl | 1 | 11.6 | 11.6 | Light |
| upgrade_dryer_loading_funnels_QTY1.stl | 1 | 46.7 | 46.7 | Strong |
| upgrade_tpu_hand_wheel_QTY1.stl | 1 | 4.5 | 4.5 | Strong |
| upgrade_tpu_pressure_lever_QTY1.stl | 1 | 3.1 | 3.1 | Strong |
| upgrade_cable_pad_QTY1.stl | 1 | 1.8 | 1.8 | Strong |
| upgrade_cable_bushing_QTY1.stl | 1 | 0.9 | 0.9 | Strong |
| upgrade_dryer_roller_QTY4.stl | 4 | 6.5 | 26.0 | Light |
| upgrade_dryer_saddle_QTY4.stl | 4 | 14.2 | 56.8 | Strong |
| upgrade_vent_body_QTY1.stl | 1 | 14.5 | 14.5 | Light |
| upgrade_vent_cap_QTY1.stl | 1 | 5.4 | 5.4 | Light |
| upgrade_vent_shutter_QTY1.stl | 1 | 2.0 | 2.0 | Light |

### Stage 6 Tools 5 and 6
| File | Copies | Grams each | Grams total | Settings |
|---|---|---|---|---|
| upgrade_tpu_extruder_bracket_QTY1.stl | 1 | 18.7 | 18.7 | Strong |
| upgrade_tpu_tool_back_QTY1.stl | 1 | 4.1 | 4.1 | Strong |
| yudx_411_tool_back_QTY1.stl | 1 | 4.0 | 4.0 | Strong |
| yudx_412_quick_dock_QTY2.stl | 2 | 51.3 | 102.6 | Strong |
| upgrade_dock_block_QTY2.stl | 2 | 2.3 | 4.6 | Strong |
| upgrade_dock_knob_QTY2.stl | 2 | 1.2 | 2.4 | Strong |
| upgrade_tube_holder_QTY2.stl | 2 | 4.2 | 8.4 | Strong |

### Extras, not in the totals
| File | Copies | Grams each | Grams total | Settings |
|---|---|---|---|---|
| upgrade_usb_mount_QTY1.stl | 1 | 35.1 | 35.1 | Strong |
| upgrade_air_flap_QTY1.stl | 1 | 36.9 | 36.9 | Light |

## Order in ABS

### Stage 1 Printer with 4 tools
| File | Copies | Grams each | Grams total |
|---|---|---|---|
| voron_a_drive_frame_lower_QTY1.stl | 1 | 23.1 | 23.1 |
| voron_a_drive_frame_upper_QTY1.stl | 1 | 22.5 | 22.5 |
| voron_b_drive_frame_lower_QTY1.stl | 1 | 21.3 | 21.3 |
| voron_b_drive_frame_upper_QTY1.stl | 1 | 22.1 | 22.1 |
| voron_belt_tensioner_a_QTY2.stl | 2 | 1.9 | 3.8 |
| voron_belt_tensioner_b_QTY2.stl | 2 | 1.9 | 3.8 |
| voron_cable_cover_QTY1.stl | 1 | 7.5 | 7.5 |
| voron_endstop_pod_D2F_switch_QTY1.stl | 1 | 8.2 | 8.2 |
| voron_front_idler_left_lower_QTY1.stl | 1 | 7.9 | 7.9 |
| voron_front_idler_left_upper_QTY1.stl | 1 | 13.8 | 13.8 |
| voron_front_idler_right_lower_QTY1.stl | 1 | 13.6 | 13.6 |
| voron_front_idler_right_upper_QTY1.stl | 1 | 8.2 | 8.2 |
| voron_nozzle_probe_QTY1.stl | 1 | 6.8 | 6.8 |
| voron_tensioner_left_QTY1.stl | 1 | 7.3 | 7.3 |
| voron_tensioner_right_QTY1.stl | 1 | 7.3 | 7.3 |
| voron_xy_joint_cable_bridge_2hole_QTY1.stl | 1 | 8.8 | 8.8 |
| voron_xy_joint_left_lower_MGN12_QTY1.stl | 1 | 30.9 | 30.9 |
| voron_xy_joint_left_upper_MGN12_QTY1.stl | 1 | 11.7 | 11.7 |
| voron_xy_joint_right_lower_MGN12_QTY1.stl | 1 | 31.5 | 31.5 |
| voron_xy_joint_right_upper_MGN12_QTY1.stl | 1 | 11.2 | 11.2 |
| voron_z_belt_clip_lower_QTY4.stl | 4 | 2.4 | 9.6 |
| voron_z_belt_clip_upper_QTY4.stl | 4 | 2.5 | 10.0 |
| voron_z_chain_bottom_anchor_QTY1.stl | 1 | 9.2 | 9.2 |
| voron_z_chain_guide_QTY1.stl | 1 | 5.7 | 5.7 |
| voron_z_chain_retainer_bracket_QTY2.stl | 2 | 0.5 | 1.0 |
| voron_z_drive_baseplate_a_QTY2.stl | 2 | 10.1 | 20.2 |
| voron_z_drive_baseplate_b_QTY2.stl | 2 | 10.1 | 20.2 |
| voron_z_drive_main_a_QTY2.stl | 2 | 38.9 | 77.8 |
| voron_z_drive_main_b_QTY2.stl | 2 | 38.9 | 77.8 |
| voron_z_drive_retainer_a_QTY2.stl | 2 | 19.0 | 38.0 |
| voron_z_drive_retainer_b_QTY2.stl | 2 | 19.0 | 38.0 |
| voron_z_joint_lower_QTY4.stl | 4 | 8.8 | 35.2 |
| voron_z_joint_upper_QTY4.stl | 4 | 6.4 | 25.6 |
| voron_z_motor_mount_a_QTY2.stl | 2 | 11.5 | 23.0 |
| voron_z_motor_mount_b_QTY2.stl | 2 | 11.5 | 23.0 |
| voron_z_tensioner_9mm_QTY4.stl | 4 | 8.0 | 32.0 |
| voron_z_tensioner_bracket_a_QTY2.stl | 2 | 12.6 | 25.2 |
| voron_z_tensioner_bracket_b_QTY2.stl | 2 | 12.6 | 25.2 |
| yudx_404_part_fan_mount_slim_QTY1.stl | 1 | 28.1 | 28.1 |
| yudx_410_tool_front_QTY4.stl | 4 | 9.5 | 38.0 |
| yudx_413_dock_air_guide_QTY4.stl | 4 | 4.4 | 17.6 |
| yudx_414_nozzle_cleaner_QTY4.stl | 4 | 11.1 | 44.4 |

### Stage 6 Tools 5 and 6
| File | Copies | Grams each | Grams total |
|---|---|---|---|
| upgrade_tpu_tool_front_QTY1.stl | 1 | 9.6 | 9.6 |
| yudx_410_tool_front_QTY1.stl | 1 | 9.5 | 9.5 |
| yudx_413_dock_air_guide_QTY2.stl | 2 | 4.4 | 8.8 |
| yudx_414_nozzle_cleaner_QTY2.stl | 2 | 11.1 | 22.2 |
