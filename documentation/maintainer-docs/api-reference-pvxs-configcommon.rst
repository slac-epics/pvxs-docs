.. _maintainer_api_reference_pvxs_configcommon:

pvxs::impl::ConfigCommon
========================

``pvxs::impl::ConfigCommon`` holds the settings that ``pvxs::client::Config``
and ``pvxs::server::Config`` inherit: the ports (``tcp_port``, ``udp_port``,
``tls_port``), the connection inactivity timeout (``tcpTimeout``), the
keychain file (``tls_keychain_file``), how a server treats client certificates
(``tls_client_cert_required``), and the switch ``tls_disabled`` and, for a
server only, ``tcp_disabled`` and ``udp_disabled``. Its methods for the
certificate status check, stapling, the own-certificate status check, the
request timeout, the certificate PV prefix and the keychain password are Expert
API: they exist only when you define ``PVXS_ENABLE_EXPERT_API`` before you
include any pvxs header.

.. doxygenstruct:: pvxs::impl::ConfigCommon
   :members:
   :no-link:
