# Christie H Series Projector Driver

#### Driver ID: CDHSV1

## Driver Summary

- **Transport:** Serial over TCP/IP and RS-232
- **Implementation:** Work in progress
- **Testing:** Implementation is being developed against the API specification published by Christie Digital. Real-world hardware testing has not yet been performed.

## Overview

This module provides a driver and abstraction layer for Christie H Series projectors, supporting communication over serial connections and TCP/IP.

The driver is developed against Christie's published API specification. Although implemented features follow the documented protocol, compatibility and behaviour with physical projector hardware remain unverified.

## Supported Hardware

Hardware compatibility is currently unverified.

| Projector | Driver Support | Hardware Verification |
|---|---|---|
| Christie D12WU-H | In development | Untested |
| Christie D12HD-H | In development | Untested |

## Features

Feature implementation and testing status will be documented here.

| Feature | Implementation | Hardware Verification |
|---|---|---|
| Connection management | In progress | Untested |
| Power control | In progress | Untested |
| Input selection | Roadmap | Untested |
| Status queries | In progress | Untested |

## Installation

The driver is currently distributed as part of the main project libraries repository.

Standalone installation instructions will be provided once the driver is available as an independent package.

## Usage

Usage examples will be provided as the driver implementation develops.

## Configuration

Connection parameters and configuration options will be documented here.

## Limitations

- No real-world hardware testing has been performed.
  - Initial hardware testing is currently planned for the first half of Q1 2027.
- Behaviour is based on Christie's published API specification.
- Hardware-specific differences may exist between projector models and firmware versions.

## Contact and Maintenance

This driver is maintained as part of the core PyTK library, with Morph Tollon as its primary author and maintainer.

### Urgent and Show-Critical Enquiries

For urgent, show-critical enquiries, bug reports or issues, please contact:

**Email:** [code@morphtollon.co.uk](mailto:code@morphtollon.co.uk?subject=Show%20Critical%20Or%20Urgent%20%7C%20Project%3A%20PyTK%20%7C%20Driver%3A%20CDHSV1)

Please include the driver ID (CDHSV1), a description of the issue and any relevant logs or error messages.

### General Enquiries and Community Support

For general enquiries, community support, non-urgent bug reports, feature requests and documentation clarification, please open an issue in the PyTK repository.

Please reference the driver ID (CDHSV1) when submitting an issue.

### Commercial Support and Bespoke Development

PyTK is an independently maintained project. General maintenance, bug fixes, troubleshooting, community support and reasonable feature requests are welcomed.

If you encounter an issue, are struggling to get something working or believe you've found a bug, please get in touch. I understand that software used in live production environments doesn't always fail at convenient times, and I'm happy to help where I can. Where possible, I'll do my best to assist with show-critical issues.

However, the availability of community support should not be interpreted as an offer of unlimited free development or consultancy.

Requests for bespoke functionality, custom integrations, dedicated development, project-specific adaptations or other work extending beyond the normal responsibilities of an open-source maintainer may be subject to commercial rates.

This applies particularly to requests made on behalf of manufacturers, commercial organisations, production companies and producers seeking functionality or support for a specific production or installation.

If your requirements extend beyond normal project maintenance, please expect a discussion about scope, availability and costs before work is undertaken.

Commercial support and development services are separate from the software licence. Use of PyTK remains governed by the terms of the MIT Licence.

**PyTK is free to use. The maintainer's professional time is not necessarily free.**

## Documentation

- [Christie H Series Serial API Reference (PDF)](https://www.christiedigital.com/globalassets/resources/public/020-102019-03-christie-lit-tech-ref-h-series-api.pdf)

## Licence

See the repository [LICENSE](../../LICENSE) file for applicable terms.