.. _programmers_ref:

Programmers Reference
=====================

For application developers writing Secure-PVAccess-aware software. This manual
covers building the libraries, linking executables, writing clients, servers,
and IOCs, building custom authenticators, and understanding the monitoring and
performance hooks SPVA adds around the protocol.

Protocol implementations
------------------------

The :doc:`/protocol-spec/index` defines Secure PVAccess normatively: the wire format,
TLS 1.3 transport, certificate lifecycle, certificate status protocol, and
authentication/authorization semantics. What follows in this manual are
implementations of that protocol in three languages, each with a different
degree of coverage of the full specification.

.. list-table::
   :widths: 15 25 20 40
   :header-rows: 1

   * - Language
     - Library
     - Distribution
     - Protocol coverage notes
   * - **C++**
     - pvxs + pvxs-cms
     - Built from source (see :doc:`building`)
     - Full implementation. All Secure PVAccess features: mutual TLS,
       certificate status monitoring, certificate requests, renewal,
       authenticator plugins, IOC support, EXPERT API, OCSP stapling.
   * - **Python**
     - P4P (Cython/C++ wrapper over pvxs)
     - Built from source from ``slac-epics/p4p-tls`` (see :doc:`building`)
     - Inherits all pvxs capabilities through the C++ binding. TLS and
       certificate status work transparently. Certificate requests and
       renewal must be driven by the ``authnxxx`` tools; P4P has no API for
       them. No EXPERT API surface.

       **ACF grammar note:** P4P has its own ACF parser (``p4p.asLib``,
       written in Python) used by the ``pvagw`` gateway. It evaluates the
       ``METHOD``, ``AUTHORITY``, and ``PROTOCOL`` predicates, and matches
       no UAG subject entry. See :ref:`acf_implementation_coverage`.
   * - **Java**
     - Phoebus ``core-pva``
     - ``org.phoebus:core-pva`` (Maven Central)
     - Independent re-implementation of PVAccess and Secure PVAccess.
       Supports mutual TLS, certificate status monitoring, and server-side
       identity inspection. It has no API for certificate requests or
       renewal: use the ``authnxxx`` tools to obtain certificates.

All three implementations share the same wire protocol and the same PKCS#12
keychain file format. Of the TLS environment variables, Phoebus reads only
``EPICS_PVA_TLS_KEYCHAIN``, ``EPICS_PVAS_TLS_KEYCHAIN``,
``EPICS_PVAS_TLS_PORT``, and the ``client_cert=require`` token of
``EPICS_PVAS_TLS_OPTIONS``. Its keychain defaults are described in
:ref:`Configuring TLS across implementations <spva_tls_across_implementations>`.
A certificate issued by PVACMS and installed by
``authnstd`` or ``authnkrb`` works unchanged with C++, Python, and Java
clients talking to each other or to a C++ IOC.

Start with :doc:`building` to get the libraries and tools built, then
:doc:`tools` for a map of all executables and a step-by-step guide to
standing up PVACMS, obtaining certificates, and verifying your
environment before writing any application code.

.. toctree::
   :maxdepth: 2

   building
   tools
   applications
   authenticator-plugins
   performance
   configuration
   spva-tls
   spva-authentication
   spva-authorization
   cert-management
   expert-api

.. seealso::

   :doc:`/shared/spvaglossary`: definitions of Secure PVAccess terms used across this manual.
