.. _quick_start:

|guide| Quick Start PVXS
========================


    Secure PVAccess is the PVAccess protocol secured with TLS. It encrypts connections, and it
    identifies servers, and clients that have certificates, with X.509 certificates. EPICS access
    control can then decide on identities that a certificate authority vouches for. PVACMS, the
    certificate management service, issues the certificates and publishes their status.


This quick start |guide| builds *epics-base*, *pvxs*, and *pvxs-cms* with Secure PVAccess, runs
PVACMS, and manages its certificates. The examples run in containers, so that you can try the
protocol and the tools before you deploy them on your network.
See :ref:`secure_pvaccess` for the general documentation.

Other quick start guides:

- :ref:`quick_start_std`
- :ref:`quick_start_krb`
- :ref:`quick_start_ldap`

|learn| You will learn
****************************

- :ref:`Building epics-base, PVXS, and PVACMS <spva_qs_build_and_deploy>`
- :ref:`Running PVACMS to manage certificates <spva_qs_pvacms>`
- :ref:`Managing certificates as an administrator <spva_qs_admin>`

|pre-packaged|\Prepackaged
****************************

To try PVACMS without building it, use the prepackaged image. Open two terminals.

|1| Run PVACMS
-----------------------

- |terminal|\¹
- Start a container named ``pvxs_cms`` from the image that holds epics-base, PVXS, and PVACMS:

.. code-block:: shell

    docker run -it --name pvxs_cms ghcr.io/slac-epics/pvxs-cms:latest

- In the container, add the PVXS and PVACMS programs to your ``PATH``, and start PVACMS. The image
  sets ``PROJECT_HOME`` to ``/opt/epics``:

.. code-block:: shell

    export EPICS_HOST_ARCH=$(${PROJECT_HOME}/epics-base/startup/EpicsHostArch)
    export PATH="${PROJECT_HOME}/pvxs-cms/bin/${EPICS_HOST_ARCH}:${PROJECT_HOME}/pvxs/bin/${EPICS_HOST_ARCH}:$PATH"
    pvacms

.. code-block:: console

    Certificate DB created  : /root/.local/share/pva/1.5/certs.db
    Keychain file created   : /root/.config/pva/1.5/cert_auth.p12
    Created Default ACF file: /root/.config/pva/1.5/pvacms.acf
    Trust anchor file       : /root/.config/pva/1.5/trust_anchor.p12
    Keychain file created   : /root/.config/pva/1.5/admin.p12
    Keychain file created   : /root/.config/pva/1.5/pvacms.p12
    +=======================================+=======================================
    | EPICS Secure PVAccess Certificate Management Service v1.1.0
    +---------------------------------------+---------------------------------------
    | Certificate Database                  : /root/.local/share/pva/1.5/certs.db
    | Certificate Authority                 : CN = EPICS Root Certificate Authority, OU = EPICS Certificate Authority, O = certs.epics.org, C = US
    | Issuer ID                             : 8945e7ae
    | Issuer SKID                           : 8945e7ae24df14b1000cd633d3e93c1f9dcda44b
    | Certificate Authority Keychain File   : /root/.config/pva/1.5/cert_auth.p12
    | PVACMS Keychain File                  : /root/.config/pva/1.5/pvacms.p12
    | PVACMS Access Control File            : /root/.config/pva/1.5/pvacms.acf
    +---------------------------------------+---------------------------------------
    | PVACMS Service Running                |
    +=======================================+=======================================

On its first start, PVACMS creates its certificate database, a certificate authority, an access
control file, a trust anchor file, an administrator's keychain, and its own keychain. Your PVACMS
has its own certificate authority, so its identifiers differ from the ones on this page. Leave it
running.

|2| Run tools
----------------------

- |terminal|\²
- Open a second shell in the same container:

.. code-block:: shell

    docker exec -it pvxs_cms /bin/bash

- Set up the environment, and use the administrator's keychain:

.. code-block:: shell

    export EPICS_HOST_ARCH=$(${PROJECT_HOME}/epics-base/startup/EpicsHostArch)
    export PATH="${PROJECT_HOME}/pvxs-cms/bin/${EPICS_HOST_ARCH}:${PROJECT_HOME}/pvxs/bin/${EPICS_HOST_ARCH}:$PATH"
    export EPICS_PVA_TLS_KEYCHAIN=~/.config/pva/1.5/admin.p12

- List the certificates that PVACMS has issued:

.. code-block:: shell

    pvxcert --list

.. code-block:: console

    Certificate                    Type       Subject                                                                                    Status  Expires                  Issued                   Status changed           Renew by                 Request
    8945e7ae:14146527089551903681  CLIENT     CN=admin,C=US                                                                              VALID   2027-06-14 16:59:42 UTC  2026-12-14 16:59:42 UTC  2026-12-14 16:59:42 UTC  2027-06-14 16:59:42 UTC
    8945e7ae:17838649339356181037  IOC        CN=PVACMS Service,OU=EPICS PVA Certificate Management Service,O=certs.epics.org,C=US       VALID   2030-12-14 16:59:42 UTC  2026-12-14 16:59:42 UTC  2026-12-14 16:59:42 UTC  2030-12-14 16:59:42 UTC
    8945e7ae:05552388057410477412  CERT_AUTH  CN=EPICS Root Certificate Authority,OU=EPICS Certificate Authority,O=certs.epics.org,C=US  VALID   2030-12-14 16:59:42 UTC  2026-12-14 16:59:42 UTC  2026-12-14 16:59:42 UTC  2030-12-14 16:59:42 UTC
    8945e7ae:05552388057410477412  ROOT_AUTH  CN=EPICS Root Certificate Authority,OU=EPICS Certificate Authority,O=certs.epics.org,C=US  VALID   2030-12-14 16:59:42 UTC  2026-12-14 16:59:42 UTC  2026-12-14 16:59:42 UTC  2030-12-14 16:59:42 UTC  SELF

- Show the administrator's keychain and the status of its certificate:

.. code-block:: shell

    pvxcert -f ~/.config/pva/1.5/admin.p12

.. code-block:: console

    Certificate Details:
    ============================================

    Certificate ID : 8945e7ae:14146527089551903681
    Entity Subject : CN=admin, C=US
    Issuer Subject : CN=EPICS Root Certificate Authority, OU=EPICS Certificate Authority, O=certs.epics.org, C=US
    Valid From     : 2026-12-14 16:59:42 UTC
    Expires On     : 2027-06-14 16:59:42 UTC
    --------------------------------------------
    Primary Root CA         : CN=EPICS Root Certificate Authority, OU=EPICS Certificate Authority, O=certs.epics.org, C=US

    Certificate Status:
    ============================================
    Certificate ID: 8945e7ae:14146527089551903681
    Status        : VALID
    Status Issued : 2026-12-14 17:00:38 UTC
    Status Expires: 2026-12-14 17:30:38 UTC
    --------------------------------------------

|step-by-step| Step-by-step
****************************

|step| Docker image
--------------------------------------------

- |terminal|\¹
- Start a container named ``ubuntu_pvxs`` from the Ubuntu image:

.. code-block:: shell

    docker run -it --name ubuntu_pvxs ubuntu:latest /bin/bash

where:

- ``--name ubuntu_pvxs``: names the container
- ``ubuntu:latest``: the image that the rest of this guide uses
- ``/bin/bash``: the command that the container runs

.. _spva_qs_build_and_deploy:

|step| Build PVXS and PVACMS
-------------------------------------------------

|1| Environment
^^^^^^^^^^^^^^^^^^^^^^^^^^

- Make a working directory for the source and build trees:

.. code-block:: shell

    export PROJECT_HOME=/opt/epics
    mkdir -p ${PROJECT_HOME}

On macOS, choose a directory that you can write to, for example ``export PROJECT_HOME=~/epics``.

|2| Requirements
^^^^^^^^^^^^^^^^^^^^^^^^

The build needs a C++11 compiler, GNU make, Perl, and git, and the development files for OpenSSL
3.0 or later, libevent 2 built with OpenSSL support, and SQLite 3.

In the Ubuntu container
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. code-block:: shell

    apt-get update
    apt-get install -y \
           build-essential \
           ca-certificates \
           git \
           libssl-dev \
           libevent-dev \
           libsqlite3-dev

On Fedora
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. code-block:: shell

    dnf install -y \
           gcc-c++ \
           git \
           make \
           perl \
           openssl-devel \
           libevent-devel \
           sqlite-devel

On macOS
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

macOS provides Perl and SQLite.

- Install the Xcode command line tools, which provide the compiler, make, and git:

.. code-block:: shell

    xcode-select --install

- Install libevent with `Homebrew <https://brew.sh>`_, and list the OpenSSL that it depends on:

.. code-block:: shell

    brew install libevent
    brew deps libevent

.. code-block:: console

    ca-certificates
    openssl@4

- Tell the build where both are. Name the OpenSSL that ``brew deps libevent`` lists, because TLS
  clients built against a second OpenSSL never connect:

.. code-block:: shell

    cat >> ${PROJECT_HOME}/CONFIG_SITE.local <<EOF
    LIBEVENT = $(brew --prefix libevent)
    OPENSSL = $(brew --prefix openssl@4)
    EOF

|3| Build epics-base
^^^^^^^^^^^^^^^^^^^^

.. code-block:: shell

    cd ${PROJECT_HOME}
    git clone --branch 7.0-secure-pvaccess https://github.com/slac-epics/epics-base-tls.git epics-base
    cd epics-base

    make -j10 all
    cd ${PROJECT_HOME}

|4| Configure
^^^^^^^^^^^^^^^^^^^^^^^^

- Tell the PVXS and PVACMS builds where to find PVXS and epics-base:

.. code-block:: shell

    cd ${PROJECT_HOME}
    cat >> RELEASE.local <<EOF
    PVXS = \$(TOP)/../pvxs
    EPICS_BASE = \$(TOP)/../epics-base
    EOF

|5| Build PVXS
^^^^^^^^^^^^^^

.. code-block:: shell

    cd ${PROJECT_HOME}
    git clone --recursive --branch main https://github.com/slac-epics/pvxs-tls.git pvxs
    cd pvxs

    make -j10 all
    cd ${PROJECT_HOME}

|6| Build PVACMS
^^^^^^^^^^^^^^^^

PVACMS, ``pvxcert``, and the authenticators are in pvxs-cms. Clone it with ``--recursive``, because
the build uses its CLI11 submodule.

.. code-block:: shell

    cd ${PROJECT_HOME}
    git clone --recursive --branch main https://github.com/slac-epics/pvxs-cms.git pvxs-cms
    cd pvxs-cms

    make -j10 all
    cd ${PROJECT_HOME}

The PVXS programs, such as ``pvxget`` and ``softIocPVX``, are in ``${PROJECT_HOME}/pvxs/bin/<arch>``,
and ``pvacms``, ``pvxcert``, and ``authnstd`` are in ``${PROJECT_HOME}/pvxs-cms/bin/<arch>``, where
``<arch>`` is the EPICS host architecture that ``${PROJECT_HOME}/epics-base/startup/EpicsHostArch``
prints.

.. _spva_qs_pvacms:


|step| PVACMS
-------------------------------------------------------

|1| Configure
^^^^^^^^^^^^^^^^^^^^^^^^^^^^

- Add the PVXS and PVACMS programs to your ``PATH``:

.. code-block:: shell

    export EPICS_HOST_ARCH=$(${PROJECT_HOME}/epics-base/startup/EpicsHostArch)
    export PATH="${PROJECT_HOME}/pvxs-cms/bin/${EPICS_HOST_ARCH}:${PROJECT_HOME}/pvxs/bin/${EPICS_HOST_ARCH}:$PATH"

PVACMS needs no other settings. The following settings are optional, and each example sets the
default value.

- Set ``XDG_DATA_HOME`` and ``XDG_CONFIG_HOME`` if they aren't set, so that the following examples
  expand to the defaults:

.. code-block:: shell

    export XDG_DATA_HOME=${XDG_DATA_HOME-~/.local/share}
    export XDG_CONFIG_HOME=${XDG_CONFIG_HOME-~/.config}

- The certificate database. PVACMS creates it if it doesn't exist:

.. code-block:: shell

    export EPICS_PVACMS_DB=${XDG_DATA_HOME}/pva/1.5/certs.db

- The certificate authority's keychain. If the file holds your certificate authority's certificate
  and key, PVACMS uses them. Otherwise PVACMS creates a certificate authority and writes it here:

.. code-block:: shell

    export EPICS_CERT_AUTH_TLS_KEYCHAIN=${XDG_CONFIG_HOME}/pva/1.5/cert_auth.p12

- The subject of the certificate authority's certificate. PVACMS uses these values only when it
  creates the certificate authority:

.. code-block:: shell

    export EPICS_CERT_AUTH_NAME="EPICS Root Certificate Authority"           # CN
    export EPICS_CERT_AUTH_ORGANIZATION="certs.epics.org"                    # organization
    export EPICS_CERT_AUTH_ORGANIZATIONAL_UNIT="EPICS Certificate Authority" # organizational unit
    export EPICS_CERT_AUTH_COUNTRY="US"                                      # country

- The keychain that PVACMS uses for itself. PVACMS creates it if it doesn't exist:

.. code-block:: shell

    export EPICS_PVACMS_TLS_KEYCHAIN=${XDG_CONFIG_HOME}/pva/1.5/pvacms.p12

- The administrator's keychain. If the file doesn't exist, PVACMS writes it when it creates a new
  certificate authority, and when you run ``pvacms --admin-keychain-new``:

.. code-block:: shell

    export EPICS_ADMIN_TLS_KEYCHAIN=${XDG_CONFIG_HOME}/pva/1.5/admin.p12

- The access control file (ACF) that controls who can administer PVACMS. If the file doesn't
  exist, PVACMS creates one that gives administrator rights to a client that connects with a
  certificate whose CN is ``admin`` and that this certificate authority issued. To add
  administrators, add their names to ``UAG(CMS_ADMIN)`` in the file, or run
  ``pvacms --admin-keychain-new``:

.. code-block:: shell

    export EPICS_PVACMS_ACF=${XDG_CONFIG_HOME}/pva/1.5/pvacms.acf

|2| Run
^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: shell

    pvacms

.. code-block:: console

    Certificate DB created  : /root/.local/share/pva/1.5/certs.db
    Keychain file created   : /root/.config/pva/1.5/cert_auth.p12
    Created Default ACF file: /root/.config/pva/1.5/pvacms.acf
    Trust anchor file       : /root/.config/pva/1.5/trust_anchor.p12
    Keychain file created   : /root/.config/pva/1.5/admin.p12
    Keychain file created   : /root/.config/pva/1.5/pvacms.p12
    +=======================================+=======================================
    | EPICS Secure PVAccess Certificate Management Service v1.1.0
    +---------------------------------------+---------------------------------------
    | Certificate Database                  : /root/.local/share/pva/1.5/certs.db
    | Certificate Authority                 : CN = EPICS Root Certificate Authority, OU = EPICS Certificate Authority, O = certs.epics.org, C = US
    | Issuer ID                             : 8945e7ae
    | Issuer SKID                           : 8945e7ae24df14b1000cd633d3e93c1f9dcda44b
    | Certificate Authority Keychain File   : /root/.config/pva/1.5/cert_auth.p12
    | PVACMS Keychain File                  : /root/.config/pva/1.5/pvacms.p12
    | PVACMS Access Control File            : /root/.config/pva/1.5/pvacms.acf
    +---------------------------------------+---------------------------------------
    | PVACMS Service Running                |
    +=======================================+=======================================

.. note::

  The ``Issuer ID`` is the first eight hexadecimal digits of the ``Issuer SKID``, the subject key
  identifier of the certificate authority's certificate. Every certificate identifier from this
  PVACMS starts with it, and its PV names include it. A client names the whole ``Issuer SKID``, in
  ``EPICS_PVA_AUTH_ISSUER`` or with ``authnstd --issuer``, in its first certificate request, as the
  :ref:`quick_start_std` shows.

Leave PVACMS running in this terminal.

.. _spva_qs_admin:

|step| Test
------------------------------------------------------

|1| Configure
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

- |terminal|\²
- Open a shell in the same container. If you built on macOS, open a second terminal instead:

.. code-block:: shell

    docker exec -it ubuntu_pvxs /bin/bash

- Set ``PROJECT_HOME`` to the directory that you built in, and set ``PATH``:

.. code-block:: shell

    export PROJECT_HOME=/opt/epics
    export EPICS_HOST_ARCH=$(${PROJECT_HOME}/epics-base/startup/EpicsHostArch)
    export PATH="${PROJECT_HOME}/pvxs-cms/bin/${EPICS_HOST_ARCH}:${PROJECT_HOME}/pvxs/bin/${EPICS_HOST_ARCH}:$PATH"

- Use the administrator's keychain, because the following steps include administrator operations:

.. code-block:: shell

    export EPICS_PVA_TLS_KEYCHAIN=~/.config/pva/1.5/admin.p12


|2| Get status
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

- List the certificates:

.. code-block:: shell

    pvxcert --list

.. code-block:: console

    Certificate                    Type       Subject                                                                                    Status  Expires                  Issued                   Status changed           Renew by                 Request
    8945e7ae:14146527089551903681  CLIENT     CN=admin,C=US                                                                              VALID   2027-06-14 16:59:42 UTC  2026-12-14 16:59:42 UTC  2026-12-14 16:59:42 UTC  2027-06-14 16:59:42 UTC
    8945e7ae:17838649339356181037  IOC        CN=PVACMS Service,OU=EPICS PVA Certificate Management Service,O=certs.epics.org,C=US       VALID   2030-12-14 16:59:42 UTC  2026-12-14 16:59:42 UTC  2026-12-14 16:59:42 UTC  2030-12-14 16:59:42 UTC
    8945e7ae:05552388057410477412  CERT_AUTH  CN=EPICS Root Certificate Authority,OU=EPICS Certificate Authority,O=certs.epics.org,C=US  VALID   2030-12-14 16:59:42 UTC  2026-12-14 16:59:42 UTC  2026-12-14 16:59:42 UTC  2030-12-14 16:59:42 UTC
    8945e7ae:05552388057410477412  ROOT_AUTH  CN=EPICS Root Certificate Authority,OU=EPICS Certificate Authority,O=certs.epics.org,C=US  VALID   2030-12-14 16:59:42 UTC  2026-12-14 16:59:42 UTC  2026-12-14 16:59:42 UTC  2030-12-14 16:59:42 UTC  SELF

The certificate authority appears twice: as a certificate (``CERT_AUTH``) and as the root of trust
(``ROOT_AUTH``). The ``IOC`` row is the certificate that PVACMS uses for itself.

- Get the status of the certificate authority's certificate:

.. code-block:: shell

    pvxcert 8945e7ae:05552388057410477412

.. code-block:: console

    Certificate Status:
    ============================================
    Certificate ID: 8945e7ae:05552388057410477412
    Status        : VALID
    Status Issued : 2026-12-14 17:00:38 UTC
    Status Expires: 2026-12-14 17:30:38 UTC
    --------------------------------------------

- Show the administrator's keychain:

.. code-block:: shell

    pvxcert -f ~/.config/pva/1.5/admin.p12

.. code-block:: console

    Certificate Details:
    ============================================

    Certificate ID : 8945e7ae:14146527089551903681
    Entity Subject : CN=admin, C=US
    Issuer Subject : CN=EPICS Root Certificate Authority, OU=EPICS Certificate Authority, O=certs.epics.org, C=US
    Valid From     : 2026-12-14 16:59:42 UTC
    Expires On     : 2027-06-14 16:59:42 UTC
    --------------------------------------------
    Primary Root CA         : CN=EPICS Root Certificate Authority, OU=EPICS Certificate Authority, O=certs.epics.org, C=US

    Certificate Status:
    ============================================
    Certificate ID: 8945e7ae:14146527089551903681
    Status        : VALID
    Status Issued : 2026-12-14 17:00:38 UTC
    Status Expires: 2026-12-14 17:30:38 UTC
    --------------------------------------------


|3| Revoke
^^^^^^^^^^^^^^^^^^^^^^^^^^

- Try to revoke the administrator's certificate. PVACMS refuses, because an administrator can't
  revoke their own certificate:

.. code-block:: shell

    pvxcert --revoke 8945e7ae:14146527089551903681

.. code-block:: console

    Revoke ==> CERT:STATUS:8945e7ae:14146527089551903681
    2026-12-14T18:00:38.850152000 ERR cms.certs.tool REVOKED Admin Self-Revoke not permitted on 8945e7ae:14146527089551903681 by TLS x509:8945e7ae:14146527089551903681:EPICS Root Certificate Authority/admin@127.0.0.1:54979

----------------------

Another administrator can revoke the ``admin`` certificate. To try it, add a second administrator,
``operator``.

- |terminal|\¹
- Stop PVACMS with Ctrl+C:

.. code-block:: console

    +=======================================+=======================================
    | PVACMS Service Exiting                |
    +=======================================+=======================================

- Create a keychain for ``operator``:

.. code-block:: shell

    pvacms -a ~/.config/pva/1.5/operator.p12 --admin-keychain-new operator

.. code-block:: console

    Keychain file created   : /root/.config/pva/1.5/operator.p12
    2026-12-14T18:01:00.827314000 WARN cms.certs.cms Admin user "operator" is an administrator of this PVACMS.  If the access security file was changed, restart the PVACMS for it to take effect

``--admin-keychain-new`` writes a keychain for the new administrator to the file that ``-a`` names,
adds the name to ``UAG(CMS_ADMIN)`` in the access control file, and exits. It doesn't replace a
keychain that already exists.

- Restart PVACMS, so that it reads the changed access control file:

.. code-block:: shell

    pvacms

.. code-block:: console

    +=======================================+=======================================
    | EPICS Secure PVAccess Certificate Management Service v1.1.0
    +---------------------------------------+---------------------------------------
    | Certificate Database                  : /root/.local/share/pva/1.5/certs.db
    | Certificate Authority                 : CN = EPICS Root Certificate Authority, OU = EPICS Certificate Authority, O = certs.epics.org, C = US
    | Issuer ID                             : 8945e7ae
    | Issuer SKID                           : 8945e7ae24df14b1000cd633d3e93c1f9dcda44b
    | Certificate Authority Keychain File   : /root/.config/pva/1.5/cert_auth.p12
    | PVACMS Keychain File                  : /root/.config/pva/1.5/pvacms.p12
    | PVACMS Access Control File            : /root/.config/pva/1.5/pvacms.acf
    +---------------------------------------+---------------------------------------
    | PVACMS Service Running                |
    +=======================================+=======================================

----------------------

- |terminal|\²
- As ``operator``, revoke the ``admin`` certificate:

.. code-block:: shell

    export EPICS_PVA_TLS_KEYCHAIN=~/.config/pva/1.5/operator.p12
    pvxcert --revoke 8945e7ae:14146527089551903681

.. code-block:: console

    Revoke ==> CERT:STATUS:8945e7ae:14146527089551903681 ==> Completed Successfully

- Get the status of the ``admin`` certificate:

.. code-block:: shell

    pvxcert 8945e7ae:14146527089551903681

.. code-block:: console

    Certificate Status:
    ============================================
    Certificate ID: 8945e7ae:14146527089551903681
    Status        : REVOKED
    Status Issued : 2026-12-14 17:01:11 UTC
    Status Expires: 2026-12-14 17:31:11 UTC
    Revocation Date: 2026-12-14 17:01:11 UTC
    --------------------------------------------

A client stops using its certificate for TLS once the certificate is revoked, so the ``admin``
keychain loses its administrator rights.
