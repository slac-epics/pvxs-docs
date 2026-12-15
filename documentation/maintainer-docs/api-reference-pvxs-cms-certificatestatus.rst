.. _maintainer_api_reference_pvxs_cms_certificatestatus:

cms::cert::CertificateStatus
============================

``cms::cert::CertificateStatus`` is a certificate's status without the OCSP
response bytes: the PVA status, the OCSP status, the status date, the date
until which the status is valid, and the revocation date.
``getStatusClass()`` returns ``GOOD`` for ``VALID``; ``BAD`` for ``REVOKED``,
``EXPIRED``, ``AUTHORITY_REVOKED`` and ``AUTHORITY_EXPIRED``; and ``UNKNOWN``
otherwise. ``getEffectiveStatusClass()`` returns ``UNKNOWN`` once the date until
which the status is valid has passed.

.. doxygenstruct:: cms::cert::CertificateStatus
   :project: PVXS_CMS
   :members:
   :no-link:
