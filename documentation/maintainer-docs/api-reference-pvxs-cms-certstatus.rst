.. _maintainer_api_reference_pvxs_cms_certstatus:

cms::cert::CertStatus
=====================

``cms::cert::CertStatus`` is the base of ``PVACertStatus`` and
``OCSPCertStatus``: a status as its enumeration index (``i``) and name
(``s``). Its static functions build the structure of the certificate status PV
(``getStatusPrototype()``) and read identifiers from certificates: the issuer
identifier, which is the first eight hexadecimal digits of the issuer's SKID,
the full SKID computed from a public key, and the CN.

.. doxygenstruct:: cms::cert::CertStatus
   :project: PVXS_CMS
   :members:
   :no-link:
