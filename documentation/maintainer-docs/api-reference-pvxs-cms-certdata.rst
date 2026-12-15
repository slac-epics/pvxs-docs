.. _maintainer_api_reference_pvxs_cms_certdata:

cms::cert::CertData
===================

``cms::cert::CertData`` holds the contents of a keychain: the certificate
(``cert``), the certificate authority chain (``cert_auth_chain``) and the key
pair (``key_pair``). ``IdFileFactory::getCertDataFromFile()`` returns one read
from a keychain file.

.. doxygenstruct:: cms::cert::CertData
   :project: PVXS_CMS
   :members:
   :no-link:
