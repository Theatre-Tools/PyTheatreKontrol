# Python Theatre Kontrol (PyTK)

**A Python framework for controlling theatre and live entertainment equipment through a unified, driver-based architecture.**

PyTK aims to provide a consistent, hardware-agnostic interface for controlling equipment across the theatre, entertainment and live events industries.

Whether you're controlling a lighting console, projector, audio processor or another piece of production equipment, PyTK aims to make the underlying hardware and communication protocol largely irrelevant to the application using it.

The project is built around a modular driver architecture, allowing hardware-specific implementations to be developed independently while maintaining a consistent interface for users and developers.

## Core Features

- **Unified Control Interface:** Provide consistent interfaces for controlling equipment across different manufacturers, hardware platforms and communication protocols.
- **Modular Driver Architecture:** Add support for new equipment through independent device drivers, keeping manufacturer-specific logic out of the core library.
- **Protocol Agnostic:** Abstract communication protocols such as OSC, TCP/IP, RS-232 and other supported transports behind consistent interfaces.
- **Manufacturer Independence:** Standardise control operations across compatible equipment. A `Go` command should be a `Go` command, regardless of the manufacturer or underlying protocol.
- **Extensible Design:** Make it straightforward to develop new drivers and extend hardware compatibility without modifying the core library.
- **Capability-Based Compatibility:** Allow applications to work with different hardware implementations through shared interfaces, provided the required capabilities are supported.

## Project Philosophy

The goal of PyTK is to build a family of interoperable libraries and device drivers capable of controlling a broad range of equipment used in theatre and live events.

Rather than implementing support for every manufacturer and device directly within the core library, PyTK uses a driver-based architecture. Each driver is responsible for translating standardised operations into the commands and protocols required by its target hardware.

This allows the core library to remain hardware agnostic while providing a framework for developing and maintaining support for an increasingly broad range of equipment.

**Device support should be a driver, not a reason to modify the core library.**

The intention is to make developing new drivers as straightforward as possible, allowing developers to add support for equipment without needing to understand or modify the entire PyTK codebase.

## Architecture and Drivers

PyTK is designed around a separation of concerns between the core framework, communication transports and individual device drivers.

- **Core Libraries:** Provide common interfaces, abstractions, utilities and shared functionality.
- **Transports:** Handle the underlying communication mechanisms, such as OSC, TCP/IP and serial communication.
- **Device Drivers:** Implement manufacturer- and model-specific behaviour, translating standardised operations into hardware-specific commands.

Drivers are intended to be independently maintainable and, where appropriate, independently distributable.

Each driver may have its own documentation, supported hardware list, implementation status, hardware verification status and known limitations.

For information about a particular device integration, refer to its individual driver documentation.

## Architecture and Development Direction

PyTK is an actively evolving project. Its core architecture, interfaces and driver implementation standards are expected to develop as additional hardware integrations are introduced.

Currently, device drivers are implemented as specialised Python modules or libraries that extend and utilise existing PyTK core classes, such as lens control, power management and other shared functionality.

This approach allows manufacturer-specific implementations to reuse common functionality while keeping hardware-specific logic separate from the core framework.

### Long-Term Direction

The long-term ambition is to provide a more abstract and configuration-driven approach to device management.

Ideally, applications should be able to interact with standardised equipment interfaces without needing to concern themselves with the underlying manufacturer, communication protocol or driver implementation.

For example, changing between compatible projector models should eventually require minimal changes to application code, with the appropriate driver and device configuration handling the differences.

Another objective is to support defining equipment and its configuration externally, potentially through formats such as YAML or JSON, rather than requiring every device to be instantiated manually in Python.

The exact implementation of these features has not yet been established. They will be explored and refined as the driver ecosystem develops.

**PyTK's current architecture should be considered developmental. Existing interfaces, driver structures and configuration methods may change substantially as the framework matures.**

## A Note on Vocabulary

Parts of PyTK, particularly the lighting framework, use terminology and concepts derived from ETC Eos.

This is largely a reflection of my own background and experience. Eos is the lighting platform I work with most frequently, and its terminology is something I naturally gravitate towards when designing control interfaces.

I appreciate that this may not always be the most universally applicable vocabulary, particularly when working across different manufacturers and equipment categories. Finding terminology that is intuitive and consistent across the wider entertainment industry is an ongoing consideration.

## Scope of Support

The long-term ambition is to support as much of the theatre and live events technology ecosystem as possible.

This includes, but is not limited to:

- **Lighting:** Lighting consoles, dimmers, LED fixtures, architectural lighting systems and control infrastructure.
- **Video and Projection:** Projectors, media servers, video processors, displays and related equipment.
- **Audio:** Audio consoles, processors, amplifiers, playback systems and audio networking infrastructure.
- **Control and Automation:** Show control systems, automation equipment, relay systems and general-purpose control hardware.
- **Networking and Infrastructure:** Networked equipment, monitoring systems and infrastructure management.

The intention is not simply to support a large number of devices, but to make that support consistent and interchangeable wherever the underlying hardware capabilities allow it.

Ideally, changing a projector should not require rewriting an entire application. If two projectors expose the same capabilities through their respective drivers, changing the driver should be all that's necessary.

The same principle applies across the wider framework.

Whether the underlying communication uses OSC, TCP/IP, serial communication or something else entirely, the application interacting with the driver should not need to care.

***In an ideal world, it shouldn't matter whether your command travels over Ethernet, RS-232 or a carrier pigeon. The interface should remain the same.***

## Roadmap

Please refer to [ROADMAP.md](docs/ROADMAP.md) for the current project roadmap, development priorities and future plans.

PyTK is actively evolving, and not all planned functionality or hardware integrations are currently available.

## Feature Requests and Issues

Feature requests, suggestions, bug reports and general feedback are welcome.

Please open an issue on the GitHub repository, providing as much relevant information as possible.

Feature requests are prioritised according to project requirements, technical feasibility and community feedback. Submitting a feature request does not guarantee implementation.

For issues relating to a specific device driver, please include its Driver ID where one is available.

## Contributing

Contributions to PyTK are welcome. Whether you're fixing a bug, improving existing functionality or developing support for additional hardware, contributions are appreciated.

If you would like to contribute:

1. Fork the repository and create a new branch for your feature or bug fix.
2. Make your changes, ensuring they are appropriately documented and tested.
3. Submit a pull request with a clear description of the changes and the problem they address.
4. Allow time for review and feedback before changes are merged.

Contributions should follow the existing project architecture and coding conventions. New device integrations should, wherever possible, be implemented as drivers rather than introducing hardware-specific logic into the core libraries.

Please discuss substantial changes or new architectural features through an issue before undertaking significant development.

## Commercial Support and Bespoke Development

PyTK is an independently maintained open-source project. General maintenance, bug reports, troubleshooting, community support and reasonable feature requests are welcomed.

If you encounter an issue, are struggling to get something working or believe you've found a bug, please get in touch. I understand that software used in live production environments doesn't always fail at convenient times, and I'm happy to help where I can. Where possible, I'll do my best to assist with show-critical issues.

However, the availability of community support should not be interpreted as an offer of unlimited free development or consultancy.

Requests for bespoke functionality, custom integrations, dedicated development, project-specific adaptations or other work extending beyond the normal responsibilities of an open-source maintainer may be subject to commercial rates.

This applies particularly to requests made on behalf of manufacturers, commercial organisations, production companies and producers seeking functionality or support for a specific production or installation.

If your requirements extend beyond normal project maintenance, please expect a discussion about scope, availability and costs before work is undertaken.

Commercial support and development services are separate from the software licence. Use of PyTK remains governed by the terms of the MIT Licence.

**PyTK is free to use. The maintainer's professional time is not necessarily free.**

## AI Assistance Policy

AI tools are used during the development of PyTK as an aid to problem-solving, research and development. However, PyTK is not an AI-generated or automatically assembled codebase.

I am the sole maintainer and primary developer, and I take the maintainability, reliability and security of the project seriously.

AI tools are occasionally used to assist with unfamiliar concepts, investigate problems and produce smaller code snippets. They are not used as a substitute for understanding the codebase or making engineering decisions. I personally review, test and refine the code I publish.

I do not consider AI-generated code to be inherently reliable, particularly when maintainability, security and long-term support are concerned.

Contributors are welcome to use AI tools as part of their development workflow, but I ask that they approach them as development aids rather than substitutes for engineering judgement. All submitted code must be understood, reviewed and appropriately tested by the contributor.

## Licence

PyTK is licensed under the MIT Licence.

This permits use, modification, distribution and commercial use of the software, subject to the terms of the licence.

See the [LICENSE](LICENSE) file for the full licence terms.

## Contact

For general questions, suggestions, bug reports and community support, please use the GitHub issue tracker.

For show-critical enquiries, commercial development opportunities or other direct enquiries, you can contact the maintainer:

**Email:** [code@morphtollon.co.uk](mailto:code@morphtollon.co.uk)