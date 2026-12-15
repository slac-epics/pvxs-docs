.. _maintainer_api_reference_pvxs_cms_keypair:

cms::cert::KeyPair
==================

``cms::cert::KeyPair`` holds an OpenSSL key (``pkey``) and its public key as
text (``public_key``). Built from a private key, it holds both halves; built
from public key text, it holds only the public key. An authenticator sends
``public_key`` in the ``pub_key`` field of a certificate creation request, and
PVACMS builds a public-only ``KeyPair`` from that field.

.. doxygenstruct:: cms::cert::KeyPair
   :project: PVXS_CMS
   :members:
   :no-link:
