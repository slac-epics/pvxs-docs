.. _maintainer_api_reference_pvxs_cms_certdate:

cms::cert::CertDate
===================

``cms::cert::CertDate`` holds one time both as ``time_t`` (``t``) and as text
(``s``) in the form ``2026-08-01 10:31:21 UTC``. It converts to and from
``time_t``, ``ASN1_TIME`` and that text, and its static functions parse and
format durations such as ``1y 6M 30d``.

.. doxygenstruct:: cms::cert::CertDate
   :project: PVXS_CMS
   :members:
   :no-link:
