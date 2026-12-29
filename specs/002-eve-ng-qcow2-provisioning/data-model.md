# Data Model: EVE-NG QCOW2 Provisioning

This change introduces no persistent application data model.

## File Artifacts

- **Downloaded source image**: Existing file selected from the Arista image object. Its `.qcow2` or `.vmdk` extension determines the provisioning action. The source remains in the EVE-NG VM directory.
- **EVE-NG boot disk**: Output file named `hda.qcow2`. A QCOW2 source is copied to this path; a VMDK source continues through the existing conversion.

No database, configuration schema, or serialization contract changes.
