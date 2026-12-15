.. _protocol_spec:

Protocol Specification
======================

Specifications of the three EPICS network protocols. The Channel Access and
PVAccess pages point to the specifications that the EPICS community
maintains. The Secure PVAccess page specifies what Secure PVAccess adds to
PVAccess, as pvxs, pvxs-cms, and Phoebus implement it.

The three protocols are:

- **Channel Access**: the original EPICS network protocol, which carries
  scalar and array values of process variables.
- **PVAccess**: the successor to Channel Access. It carries
  structured (PVData) values, with a richer type system and set of
  operations, and is independent of Channel Access on the wire.
- **Secure PVAccess**: PVAccess over TLS 1.3, with X.509
  certificate authentication of servers, and of clients that hold a
  certificate, certificate status monitoring, and certificate issuance
  through PVACMS. It refers to PVAccess for everything that is not
  specific to security.

.. toctree::
   :maxdepth: 1

   ca
   pva
   spva

.. seealso::

   :doc:`/shared/spvaglossary`: definitions of Secure PVAccess terms used across this manual.
