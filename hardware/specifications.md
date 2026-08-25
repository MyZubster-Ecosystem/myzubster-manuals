# Hardware Specifications for MyZubster Quantum Wallet

## Core Components
- **Processor**: Raspberry Pi Zero W
- **Interface**: Touchscreen Display (SPI/I2C)
- **Status Indicators**: 
  - LED (Red/Green) for QKD state
  - Physical Buttons (Confirm/Cancel)
- **Storage**: microSD Slot (for encrypted key storage)
- **Display**: OLED (I2C) for real-time QKD status and key generation confirmation

## QKD Implementation (BB84 Protocol)
- **Source**: Single photon source (simulated or hardware-based)
- **Detection**: Single-photon detectors
- **Logic**: Raspberry Pi Zero handles basis reconciliation and error correction.