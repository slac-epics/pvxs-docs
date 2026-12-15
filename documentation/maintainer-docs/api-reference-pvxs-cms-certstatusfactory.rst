.. _maintainer_api_reference_pvxs_cms_certstatusfactory:

cms::cert::CertStatusFactory
============================

``cms::cert::CertStatusFactory`` creates the certificate statuses that PVACMS
publishes, each with an OCSP response signed by the certificate authority key
the factory holds. A status is valid for ``cert_status_validity_mins`` minutes
plus ``cert_status_validity_secs`` seconds, 30 minutes by default. The factory
keeps references to the certificate, key and chain you pass to its
constructor, so they must outlive it.

.. doxygenclass:: cms::cert::CertStatusFactory
   :project: PVXS_CMS
   :members:
   :no-link:
