.. _maintainer_api_reference_pvxs_cms_pvacertificatestatus:

cms::cert::PVACertificateStatus
===============================

``cms::cert::PVACertificateStatus`` holds a certificate's PVA status
(``status``), ``renew_by`` and ``renewal_due``, and inherits the OCSP response
bytes and OCSP fields of ``OCSPStatus``. PVACMS creates it with
``CertStatusFactory::createPVACertificateStatus()``, which signs the response,
and publishes it on the certificate status PV.

.. doxygenstruct:: cms::cert::PVACertificateStatus
   :project: PVXS_CMS
   :members:
   :no-link:
