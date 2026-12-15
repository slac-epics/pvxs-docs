.. _quick_start_std:

|guide| Quick Start Std
========================================

This section contains a quick start |guide| for the Secure PVAccess *Standard Authenticator*.

    The Standard Authenticator is the default way to get a certificate. It takes a name, an
    organization, organizational units, and a country, from the command line, from the environment,
    or from the signed-in user and the host name, and puts them in a certificate request without
    checking them. By default, PVACMS creates these certificates in the ``PENDING_APPROVAL`` state,
    so an administrator must approve each one before you can use it.

Read the :ref:`quick_start` first. This guide starts from the ``ghcr.io/slac-epics/pvxs-cms:latest``
image, which holds the build that the :ref:`quick_start` describes, and adds a user for each role.
The steps follow the ``example/docker/spva_std`` directory of pvxs-cms.

Other quick start guides:

- :ref:`quick_start`
- :ref:`quick_start_krb`
- :ref:`quick_start_ldap`

|learn| You will learn
*********************************

- :ref:`Setting up a Secure PVAccess network administrator <spva_qs_std_admin>`
- Configuring EPICS agents: a :ref:`client <spva_qs_std_client>` and a :ref:`server <spva_qs_std_server>`
- :ref:`Creating certificates with the Standard Authenticator <spva_qs_std_create_cert>`

|pre-packaged|\Prepackaged
************************************

The ``ghcr.io/slac-epics/spva_std:latest`` image runs PVACMS as the ``pvacms`` user, and has three
more users, each set up for its role: ``admin`` holds the administrator's keychain, ``softioc``
runs an IOC, and ``client`` runs PVAccess clients. To try it, open four terminals.

|1| Load image
-------------------------------------

- |terminal|\¹
- Start a container from the prepackaged image:

.. code-block:: shell

    docker run -it --name spva_std ghcr.io/slac-epics/spva_std:latest

``supervisord`` starts PVACMS (``pvacms``) as the ``pvacms`` user, and writes the PVACMS output to
``/var/log/supervisor/pvacms.out.log``.

|2| Administrator
-------------------------------------

- |terminal|\²
- Read the ``Issuer SKID`` that PVACMS printed when it started. Each user names it in their first
  certificate request:

.. code-block:: shell

    docker exec spva_std grep 'Issuer SKID' /var/log/supervisor/pvacms.out.log

.. code-block:: console

    | Issuer SKID                           : 658993891dbcede9968889aef6f9be530ff09b6b

Your PVACMS has its own certificate authority, so use the value it prints.

- Sign in as the ``admin`` user, whose keychain holds the administrator's certificate:

.. code-block:: shell

    docker exec -it --user admin spva_std /bin/bash

|3| Service
-------------------------------------

- |terminal|\³
- Sign in as the ``softioc`` service account:

.. code-block:: shell

    docker exec -it --user softioc spva_std /bin/bash

- Name the certificate authority to trust, using the ``Issuer SKID`` your PVACMS printed, and
  request a server certificate:

.. code-block:: shell

    export EPICS_PVA_AUTH_ISSUER=658993891dbcede9968889aef6f9be530ff09b6b
    authnstd -u server

.. code-block:: console

    email this Certificate Request ID: KNWY-HN7G-D4W4-X630, to your SPVA administrator for approval
    Keychain file created   : /home/softioc/.config/pva/1.5/server.p12
    Certificate identifier  : 65899389:10263901766472048224
    Primary Root CA         : CN=EPICS Root Certificate Authority, OU=EPICS Certificate Authority, O=certs.epics.org, C=US

The ``Primary Root CA`` line names the certificate authority that the new keychain trusts.

|4| Client
-------------------------------------

- |terminal|\⁴
- Sign in as a Secure PVAccess client:

.. code-block:: shell

    docker exec -it --user client spva_std /bin/bash

- Name the same certificate authority and request a client certificate:

.. code-block:: shell

    export EPICS_PVA_AUTH_ISSUER=658993891dbcede9968889aef6f9be530ff09b6b
    authnstd

.. code-block:: console

    email this Certificate Request ID: BKGG-DWGE-JTCM-HSY0, to your SPVA administrator for approval
    Keychain file created   : /home/client/.config/pva/1.5/client.p12
    Certificate identifier  : 65899389:5720795705479675230
    Primary Root CA         : CN=EPICS Root Certificate Authority, OU=EPICS Certificate Authority, O=certs.epics.org, C=US


|5| Approve the certificates
-------------------------------------

- |terminal|\²
- Approve the server certificate:

.. code-block:: shell

    pvxcert --approve 65899389:10263901766472048224

.. code-block:: console

    Approve ==> CERT:STATUS:65899389:10263901766472048224 ==> Completed Successfully

- Approve the client certificate:

.. code-block:: shell

    pvxcert --approve 65899389:5720795705479675230

.. code-block:: console

    Approve ==> CERT:STATUS:65899389:5720795705479675230 ==> Completed Successfully


|6| Start the IOC
-------------------------------------

- |terminal|\³
- Start the IOC:

.. code-block:: shell

    softIocPVX \
        -m user=test,N=tst,P=tst \
        -d ${PROJECT_HOME}/pvxs/test/testioc.db \
        -d ${PROJECT_HOME}/pvxs/test/testiocg.db \
        -d ${PROJECT_HOME}/pvxs/test/image.db \
        -G ${PROJECT_HOME}/pvxs/test/image.json \
        -a ${PROJECT_HOME}/pvxs/test/testioc.tls.acf

The IOC starts and shows the ``epics>`` prompt. PVACMS already listens on ports 5075 and 5076 in
this container, so the IOC warns ``Server unable to bind TCP port 5075`` and
``Server unable to bind TLS port 5076`` and listens on other ports.

|7| Get a PV value
-------------------------------------

- |terminal|\⁴
- Get information about the PV ``test:enumExample`` from the IOC:

.. code-block:: shell

    pvxinfo -v test:enumExample

.. code-block:: console

    Effective config
    EPICS_PVA_AUTO_ADDR_LIST=YES
    EPICS_PVA_BROADCAST_PORT=5076
    EPICS_PVA_CERT_PV_PREFIX=CERT
    EPICS_PVA_CONN_TMO=30.000000
    EPICS_PVA_SERVER_PORT=5075
    EPICS_PVA_TLS_KEYCHAIN=/home/client/.config/pva/1.5/client.p12
    EPICS_PVA_TLS_OPTIONS=on_expiration=fallback-to-tcp
    EPICS_PVA_TLS_PORT=5076
    XDG_CONFIG_HOME=/home/client/.config
    XDG_DATA_HOME=/home/client/.local/share
    # TLS x509:65899389:10263901766472048224:EPICS Root Certificate Authority/softioc@<address>:<port>
    test:enumExample from <address>:<port>
    struct "epics:nt/NTEnum:1.0" {
        struct "enum_t" {
            int32_t index
            string[] choices
        } value
        struct "alarm_t" {
            int32_t severity
            int32_t status
            string message
        } alarm
        struct "time_t" {
            int64_t secondsPastEpoch
            int32_t nanoseconds
            int32_t userTag
        } timeStamp
        struct {
            string description
        } display
    }

The line that starts with ``# TLS`` shows that:

- the connection uses TLS,
- the server proved its identity with the X.509 certificate ``65899389:10263901766472048224``,
  the one that ``authnstd -u server`` created,
- the certificate authority ``EPICS Root Certificate Authority`` vouches for that certificate, and
- the common name of the server's certificate is ``softioc``, and the server listens at
  ``<address>:<port>``.

|step-by-step| Step-by-step
********************************

|step| Docker image
------------------------------------------

|1| Start a container
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

- |terminal|\¹
- Start a container from the image that holds epics-base, PVXS, and PVACMS. This shell runs as
  ``root``; use it for the setup steps:

.. code-block:: shell

    docker run -it --name spva_std ghcr.io/slac-epics/pvxs-cms:latest


|step| EPICS agents
-------------------------------------

This section creates a user for each role, with the environment that each one needs. The
environment variables and file locations show how to configure EPICS agents on your own network.


|1| Add users
^^^^^^^^^^^^^^^^^^^^^^^^^^^^

- Add a user for each role:

.. code-block:: shell

    for user in pvacms admin softioc client; do
        useradd -m -s /bin/bash ${user}
    done

|2| Set up the environment
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

- Give every user the PVXS and PVACMS programs:

.. code-block:: shell

    for user in pvacms admin softioc client; do
    cat >> /home/${user}/.bashrc <<'EOF'
    export XDG_DATA_HOME=${XDG_DATA_HOME-~/.local/share}
    export XDG_CONFIG_HOME=${XDG_CONFIG_HOME-~/.config}
    export PROJECT_HOME=/opt/epics
    export EPICS_HOST_ARCH=$(${PROJECT_HOME}/epics-base/startup/EpicsHostArch)
    export PATH="${PROJECT_HOME}/pvxs-cms/bin/${EPICS_HOST_ARCH}:${PROJECT_HOME}/pvxs/bin/${EPICS_HOST_ARCH}:$PATH"
    cd ~
    EOF
    done

.. _spva_qs_std_admin:

|3| Add PVACMS and an administrator
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

- As the ``pvacms`` user, create the certificate authority and the administrator's keychain:

.. code-block:: shell

    su - pvacms
    pvacms --admin-keychain-new admin

.. code-block:: console

    Certificate DB created  : /home/pvacms/.local/share/pva/1.5/certs.db
    Keychain file created   : /home/pvacms/.config/pva/1.5/cert_auth.p12
    Created Default ACF file: /home/pvacms/.config/pva/1.5/pvacms.acf
    Trust anchor file       : /home/pvacms/.config/pva/1.5/trust_anchor.p12
    Keychain file created   : /home/pvacms/.config/pva/1.5/admin.p12
    2026-12-14T18:02:11.466807000 WARN cms.certs.cms Admin user "admin" is an administrator of this PVACMS.  If the access security file was changed, restart the PVACMS for it to take effect

The command creates the following, then exits:

- the certificate database, at ``EPICS_PVACMS_DB`` or ``${XDG_DATA_HOME}/pva/1.5/certs.db`` by
  default
- the certificate authority, at ``EPICS_CERT_AUTH_TLS_KEYCHAIN`` or
  ``${XDG_CONFIG_HOME}/pva/1.5/cert_auth.p12`` by default. ``EPICS_CERT_AUTH_NAME`` (the CN),
  ``EPICS_CERT_AUTH_ORGANIZATION``, ``EPICS_CERT_AUTH_ORGANIZATIONAL_UNIT``, and
  ``EPICS_CERT_AUTH_COUNTRY`` set its subject.
- the access control file for PVACMS, at ``EPICS_PVACMS_ACF`` or
  ``${XDG_CONFIG_HOME}/pva/1.5/pvacms.acf`` by default. It makes ``admin`` an administrator, who
  can approve, deny, and revoke certificates.
- the trust anchor file ``trust_anchor.p12``, beside the certificate authority's keychain. It holds
  the root certificate alone, for you to hand out.
- the administrator's keychain, at ``EPICS_ADMIN_TLS_KEYCHAIN`` or
  ``${XDG_CONFIG_HOME}/pva/1.5/admin.p12`` by default

- Return to the ``root`` shell:

.. code-block:: shell

    exit

- Give the administrator's keychain to the ``admin`` user, as the client keychain in its default
  location:

.. code-block:: shell

    mkdir -p /home/admin/.config/pva/1.5
    mv /home/pvacms/.config/pva/1.5/admin.p12 /home/admin/.config/pva/1.5/client.p12
    chown -R admin:admin /home/admin/.config
    chmod 400 /home/admin/.config/pva/1.5/client.p12

.. _spva_qs_std_server:

|4| Configure the server user
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

- Set where the ``softioc`` user keeps its server keychain. PVAccess servers read
  ``EPICS_PVAS_TLS_KEYCHAIN``:

.. code-block:: shell

    echo 'export EPICS_PVAS_TLS_KEYCHAIN=${XDG_CONFIG_HOME}/pva/1.5/server.p12' >> /home/softioc/.bashrc

.. _spva_qs_std_client:

|5| Configure the client user
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

- Set where the ``client`` user keeps its client keychain. PVAccess clients read
  ``EPICS_PVA_TLS_KEYCHAIN``:

.. code-block:: shell

    echo 'export EPICS_PVA_TLS_KEYCHAIN=${XDG_CONFIG_HOME}/pva/1.5/client.p12' >> /home/client/.bashrc

Both paths are the defaults. The ``spva_std`` image sets them the same way.


|step| Run PVACMS
------------------

|1| Sign in as ``pvacms``
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

- |terminal|\²
- In a second terminal, sign in as the ``pvacms`` user in the same container:

.. code-block:: shell

    docker exec -it --user pvacms spva_std /bin/bash

|2| Run PVACMS
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

- Start PVACMS. It creates its own certificate, at ``EPICS_PVACMS_TLS_KEYCHAIN`` or
  ``${XDG_CONFIG_HOME}/pva/1.5/pvacms.p12`` by default:

.. code-block:: shell

    pvacms

.. code-block:: console

    Keychain file created   : /home/pvacms/.config/pva/1.5/pvacms.p12
    +=======================================+=======================================
    | EPICS Secure PVAccess Certificate Management Service v1.1.0
    +---------------------------------------+---------------------------------------
    | Certificate Database                  : /home/pvacms/.local/share/pva/1.5/certs.db
    | Certificate Authority                 : CN = EPICS Root Certificate Authority, OU = EPICS Certificate Authority, O = certs.epics.org, C = US
    | Issuer ID                             : 65899389
    | Issuer SKID                           : 658993891dbcede9968889aef6f9be530ff09b6b
    | Certificate Authority Keychain File   : /home/pvacms/.config/pva/1.5/cert_auth.p12
    | PVACMS Keychain File                  : /home/pvacms/.config/pva/1.5/pvacms.p12
    | PVACMS Access Control File            : /home/pvacms/.config/pva/1.5/pvacms.acf
    +---------------------------------------+---------------------------------------
    | PVACMS Service Running                |
    +=======================================+=======================================

.. note::

    The ``Issuer ID``, ``65899389``, is the first eight hexadecimal digits of the ``Issuer SKID``,
    the subject key identifier of the certificate authority's certificate. Every certificate
    identifier from this PVACMS starts with it. The ``softioc`` and ``client`` users name the whole
    ``Issuer SKID`` in their first certificate requests. Your PVACMS has its own certificate
    authority, so use the value it prints.

Leave PVACMS running while you run the IOC and the client.

.. _spva_qs_std_create_cert:

|step| Run the IOC
-------------------------------

|1| Sign in as ``softioc``
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

- |terminal|\³

.. code-block:: shell

    docker exec -it --user softioc spva_std /bin/bash


|2| Request a server certificate
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

- Name the certificate authority to trust, using the ``Issuer SKID`` your PVACMS printed:

.. code-block:: shell

    export EPICS_PVA_AUTH_ISSUER=658993891dbcede9968889aef6f9be530ff09b6b

Without it, ``authnstd`` refuses the first request with ``No trusted issuer available``. The
``--issuer`` option gives the same value on the command line. Later requests from the same keychain
don't need it, because the keychain holds the certificate authority.

- Request a server certificate. ``authnstd -u server`` writes the keychain that
  ``EPICS_PVAS_TLS_KEYCHAIN`` names:

.. code-block:: shell

    authnstd -u server \
      -n "IOC1" \
      -o "KLI:LI01:10" \
      --ou "FACET"

.. code-block:: console

    email this Certificate Request ID: 03ZF-50JW-2X3W-M3TN, to your SPVA administrator for approval
    Keychain file created   : /home/softioc/.config/pva/1.5/server.p12
    Certificate identifier  : 65899389:6431389452155693188
    Primary Root CA         : CN=EPICS Root Certificate Authority, OU=EPICS Certificate Authority, O=certs.epics.org, C=US

The ``Primary Root CA`` line names the certificate authority that the new keychain trusts.
``authnstd`` keeps the new keychain only if the certificate authority that answers has the
identifier you named.

.. note::

    Send the request identifier, ``03ZF-50JW-2X3W-M3TN``, to your administrator, who checks it
    before approving the certificate. Write down the certificate identifier,
    ``65899389:6431389452155693188`` (``<issuer>:<serial number>``). You need it to check, approve
    or revoke this certificate.

|3| Check that the certificate is pending approval
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

- Get the status of the certificate:

.. code-block:: shell

    pvxcert 65899389:6431389452155693188

.. code-block:: console

    Certificate Status:
    ============================================
    Certificate ID: 65899389:6431389452155693188
    Status        : PENDING_APPROVAL
    Status Issued : 2026-12-14 17:04:17 UTC
    Status Expires: 2026-12-14 17:34:17 UTC
    --------------------------------------------

|4| Sign in as ``admin``
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

- |terminal|\⁴

.. code-block:: shell

    docker exec -it --user admin spva_std /bin/bash

|5| Check the request
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

- List the certificates that wait for approval. The ``Request`` column shows each request
  identifier without hyphens. Check that it matches the identifier that the requester sent you:

.. code-block:: shell

    pvxcert --list --pending

.. code-block:: console

    Certificate                    Type    Subject                              Status            Expires                  Issued                   Status changed           Renew by                 Request
    65899389:06431389452155693188  SERVER  CN=IOC1,OU=FACET,O=KLI:LI01:10,C=US  PENDING_APPROVAL  2027-06-14 17:04:11 UTC  2026-12-14 17:04:11 UTC  2026-12-14 17:04:11 UTC  2027-06-14 17:04:11 UTC  03ZF50JW2X3WM3TN

|6| Approve the certificate
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: shell

    pvxcert --approve 65899389:6431389452155693188

.. code-block:: console

    Approve ==> CERT:STATUS:65899389:6431389452155693188 ==> Completed Successfully

|7| Check that the status changed
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: shell

    pvxcert 65899389:6431389452155693188

.. code-block:: console

    Certificate Status:
    ============================================
    Certificate ID: 65899389:6431389452155693188
    Status        : VALID
    Status Issued : 2026-12-14 17:04:21 UTC
    Status Expires: 2026-12-14 17:34:21 UTC
    --------------------------------------------


|8| Start the IOC
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

- |terminal|\³
- Back in the ``softioc`` shell, write an access control file for the IOC. The *Permissions*
  section, later on this page, explains it:

.. code-block:: shell

    cat > ~/quickstart.acf <<EOF
    AUTHORITY(AUTH_EPICS_ROOT, "EPICS Root Certificate Authority")

    UAG(OPERATORS) {
        "michael"
    }

    ASG(SPECIAL) {
        RULE(1,WRITE,TRAPWRITE) {
            UAG(OPERATORS)
            METHOD("x509")
            AUTHORITY(AUTH_EPICS_ROOT)
        }
    }
    EOF

- Start the IOC:

.. code-block:: shell

    softIocPVX \
        -m user=test,N=tst,P=tst \
        -d ${PROJECT_HOME}/pvxs/test/testioc.db \
        -d ${PROJECT_HOME}/pvxs/test/testiocg.db \
        -d ${PROJECT_HOME}/pvxs/test/image.db \
        -G ${PROJECT_HOME}/pvxs/test/image.json \
        -a ~/quickstart.acf

The IOC starts and shows the ``epics>`` prompt. PVACMS already listens on ports 5075 and 5076 in
this container, so the IOC warns ``Server unable to bind TCP port 5075`` and
``Server unable to bind TLS port 5076`` and listens on other ports.

|step| Secure PVAccess client
------------------------------

|1| Sign in as ``client``
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

- |terminal|\⁵

.. code-block:: shell

    docker exec -it --user client spva_std /bin/bash

|2| Request a client certificate
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

- Name the same certificate authority:

.. code-block:: shell

    export EPICS_PVA_AUTH_ISSUER=658993891dbcede9968889aef6f9be530ff09b6b

- Request a client certificate. ``authnstd`` writes the keychain that ``EPICS_PVA_TLS_KEYCHAIN``
  names:

.. code-block:: shell

    authnstd -u client \
      -n "greg" \
      -o "SLAC.STANFORD.EDU" \
      --ou "Controls"

.. code-block:: console

    email this Certificate Request ID: VMBD-D7P5-XPZT-2JBJ, to your SPVA administrator for approval
    Keychain file created   : /home/client/.config/pva/1.5/client.p12
    Certificate identifier  : 65899389:13491579879831712310
    Primary Root CA         : CN=EPICS Root Certificate Authority, OU=EPICS Certificate Authority, O=certs.epics.org, C=US

|3| Approve the certificate
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

- |terminal|\⁴
- In the ``admin`` shell, approve the certificate:

.. code-block:: shell

    pvxcert --approve 65899389:13491579879831712310

.. code-block:: console

    Approve ==> CERT:STATUS:65899389:13491579879831712310 ==> Completed Successfully


|4| Run a Secure PVAccess client
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

- |terminal|\⁵
- Back in the ``client`` shell, get a value:

.. code-block:: shell

    pvxget -F tree test:structExample

.. code-block:: console

    test:structExample
        struct {
            struct {
                struct {
                    int32_t queueSize = 0
                    bool atomic = true
                } _options
            } record
            ...
            struct "epics:nt/NTScalar:1.0" {
                double value = 2
                struct "alarm_t" {
                    int32_t severity = 2
                    int32_t status = 1
                    string message = "LOLO"
                } alarm
                struct "time_t" {
                    int64_t secondsPastEpoch = 1797267900
                    int32_t nanoseconds = 178391000
                    int32_t userTag = 0
                } timeStamp
                struct {
                    double limitLow = 0
                    double limitHigh = 10
                    string description = "Counter"
                    string units = "Counts"
                    int32_t precision = 0
                    struct "enum_t" {
                        int32_t index = 0
                        string[] choices = {7}["Default", "String", "Binary", "Decimal", "Hex", "Exponential", "Engineering"]
                    } form
                } display
                struct {
                    double limitLow = 0
                    double limitHigh = 10
                    double minStep = 0
                } control
                struct {
                    bool active = false
                    double lowAlarmLimit = 2
                    double lowWarningLimit = 4
                    double highWarningLimit = 6
                    double highAlarmLimit = 8
                    int32_t lowAlarmSeverity = 0
                    int32_t lowWarningSeverity = 0
                    int32_t highWarningSeverity = 0
                    int32_t highAlarmSeverity = 0
                    double hysteresis = 0
                } valueAlarm
            } calc
        }

- Check that the connection uses TLS:

.. code-block:: shell

    pvxinfo -v test:enumExample

.. code-block:: console

    Effective config
    EPICS_PVA_AUTO_ADDR_LIST=YES
    EPICS_PVA_BROADCAST_PORT=5076
    EPICS_PVA_CERT_PV_PREFIX=CERT
    EPICS_PVA_CONN_TMO=30.000000
    EPICS_PVA_SERVER_PORT=5075
    EPICS_PVA_TLS_KEYCHAIN=/home/client/.config/pva/1.5/client.p12
    EPICS_PVA_TLS_OPTIONS=on_expiration=fallback-to-tcp
    EPICS_PVA_TLS_PORT=5076
    XDG_CONFIG_HOME=/home/client/.config
    XDG_DATA_HOME=/home/client/.local/share
    # TLS x509:65899389:6431389452155693188:EPICS Root Certificate Authority/IOC1@<address>:<port>
    test:enumExample from <address>:<port>
    struct "epics:nt/NTEnum:1.0" {
        struct "enum_t" {
            int32_t index
            string[] choices
        } value
        struct "alarm_t" {
            int32_t severity
            int32_t status
            string message
        } alarm
        struct "time_t" {
            int64_t secondsPastEpoch
            int32_t nanoseconds
            int32_t userTag
        } timeStamp
        struct {
            string description
        } display
    }

.. note::

  The line that starts with ``# TLS`` shows that the connection uses TLS, that the server proved
  its identity with the X.509 certificate ``65899389:6431389452155693188``, that the certificate
  authority ``EPICS Root Certificate Authority`` vouches for that certificate, and that the common
  name of the server's certificate is ``IOC1``. The server listens at ``<address>:<port>``.


|step| Permissions
------------------------

|1| Security configuration
^^^^^^^^^^^^^^^^^^^^^^^^^^

- ``testioc.db`` puts ``test:spec`` in the ``SPECIAL`` access security group. The IOC loads it
  with ``user=test``:

.. code-block:: shell

    record(ao, "$(user):spec") {
       field(ASG, "SPECIAL")
    }

- In ``~/quickstart.acf``, the ``SPECIAL`` group lets a client write ``test:spec`` only if:

  - the common name of its certificate is ``michael``, a member of ``OPERATORS``,
  - it authenticated with an X.509 certificate, method ``x509``, and
  - ``EPICS Root Certificate Authority``, named ``AUTH_EPICS_ROOT`` in the file, issued its
    certificate.

|2| Security enforcement
^^^^^^^^^^^^^^^^^^^^^^^^^^

- Read the value, with TLS and without it. An empty ``EPICS_PVA_TLS_KEYCHAIN`` gives the client no
  keychain, so it connects without TLS:

.. code-block:: shell

    pvxget -r value test:spec

.. code-block:: console

    test:spec
        value double = 0

.. code-block:: shell

    env EPICS_PVA_TLS_KEYCHAIN= pvxget -r value test:spec

.. code-block:: console

    test:spec
        value double = 0

- Try to write the value, with TLS and without it. The IOC refuses both, because neither
  identifies the client as ``michael``:

.. code-block:: shell

    pvxput test:spec 10

.. code-block:: console

    ERROR N4pvxs6client11RemoteErrorE : Put not permitted

.. code-block:: shell

    env EPICS_PVA_TLS_KEYCHAIN= pvxput test:spec 10

.. code-block:: console

    ERROR N4pvxs6client11RemoteErrorE : Put not permitted

|3| Client authorization
^^^^^^^^^^^^^^^^^^^^^^^^^^

- Request a certificate that identifies you as ``michael``, in a keychain of its own. A new
  keychain holds no certificate authority, so this request also uses the ``EPICS_PVA_AUTH_ISSUER``
  that you set in this shell:

.. code-block:: shell

    export EPICS_PVA_TLS_KEYCHAIN=~/.config/pva/1.5/michael.p12
    authnstd -n michael

.. code-block:: console

    email this Certificate Request ID: Z59B-6JKM-MT2T-9T3H, to your SPVA administrator for approval
    Keychain file created   : /home/client/.config/pva/1.5/michael.p12
    Certificate identifier  : 65899389:15210038122727789252
    Primary Root CA         : CN=EPICS Root Certificate Authority, OU=EPICS Certificate Authority, O=certs.epics.org, C=US

- |terminal|\⁴
- In the ``admin`` shell, approve it:

.. code-block:: shell

    pvxcert --approve 65899389:15210038122727789252

.. code-block:: console

    Approve ==> CERT:STATUS:65899389:15210038122727789252 ==> Completed Successfully

- |terminal|\⁵
- Write the value as ``michael``, then read it back. ``pvxput`` prints nothing when it succeeds:

.. code-block:: shell

    pvxput test:spec 10
    pvxget -r value test:spec

.. code-block:: console

    test:spec
        value double = 10
