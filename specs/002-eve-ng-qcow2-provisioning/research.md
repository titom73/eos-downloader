# Research: EVE-NG QCOW2 Provisioning

## Decisions

### Select the setup action from the downloaded image format

- For a source image ending in `.qcow2`, copy the file to the EVE-NG boot disk path `hda.qcow2`.
- For a source image ending in `.vmdk`, retain the current VMDK-to-QCOW2 conversion path.
- Keep the downloaded source file after setup.
- In dry-run mode, log the format-appropriate action and do not copy or convert.

### Copy the pre-converted QCOW2 image

Direct copying avoids re-encoding a disk image that is already in the required format. The issue reporter recommends this approach, and the user confirmed it. It also means QCOW2 provisioning no longer depends on an image conversion utility.

Alternatives considered:

- Run the converter with an explicit QCOW2 input format: rejected because it still requires the external converter and performs unnecessary work.
- Ask the converter to detect the image format: rejected because the QCOW2 path would still require the external converter and re-encode the disk.
- Move or rename the downloaded file: rejected because the selected behavior must retain the downloaded source.

### Preserve VMDK behavior and permissions

Keep the VMDK conversion command and run the existing EVE-NG permission-repair step after either successful image setup. Do not change the CLI surface.

## Validation Approach

- Add a mocked unit scenario that provisions a QCOW2 source without resolving an image converter and verifies the boot disk copy and retained source.
- Keep a VMDK scenario proving that the established conversion command remains selected.
- Verify that dry-run performs neither image operation and logs the correct action.
- Run the repository test and quality commands; a live EVE-NG smoke test is optional because it requires an EVE-NG server and real image access.
