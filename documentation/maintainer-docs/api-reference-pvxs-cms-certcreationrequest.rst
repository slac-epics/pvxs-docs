.. _maintainer_api_reference_pvxs_cms_certcreationrequest:

cms::cert::CertCreationRequest
==============================

``cms::cert::CertCreationRequest`` is a certificate creation request as an
authenticator builds it: the authenticator ``type``, the ``credentials``, and
``ccr``, the structure sent to PVACMS through the ``CERT:CREATE`` RPC. The
``verifier`` substructure of ``ccr`` holds the fields each authenticator
defines in ``verifier_fields``.

.. doxygenstruct:: cms::cert::CertCreationRequest
   :project: PVXS_CMS
   :members:
   :no-link:
