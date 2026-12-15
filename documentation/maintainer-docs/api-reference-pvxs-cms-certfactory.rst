.. _maintainer_api_reference_pvxs_cms_certfactory:

cms::cert::CertFactory
======================

``cms::cert::CertFactory`` builds one X.509 certificate from the serial number,
key pair, subject, validity, usage and issuer given to its constructor.
``create()`` returns the certificate signed with the issuer's private key, or
self-signed when no issuer is given. Its static functions sign and verify
data, add custom extensions, and write a certificate and its chain as text
(``certAndCasToPemString()``).

.. doxygenclass:: cms::cert::CertFactory
   :project: PVXS_CMS
   :members:
   :no-link:
