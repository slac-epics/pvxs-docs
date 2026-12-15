.. _quick_start_krb:

|guide| Quick Start KRB
==================================================

This section contains a Quick Start |guide| for the Secure PVAccess *Kerberos Authenticator*.

    The Kerberos authenticator, ``authnkrb``, exchanges a Kerberos ticket for an X.509
    certificate.

    It splits the principal of your ticket at the ``@``: the name becomes the certificate's
    common name and the realm its organization, so ``softioc@EPICS.ORG`` gets
    ``CN=softioc, O=EPICS.ORG``. The certificate has no organizational unit and no country.

    ``authnkrb`` gets a service ticket for the PVACMS service principal,
    ``pvacms/cluster@EPICS.ORG``, and sends it to PVACMS with the certificate creation request,
    together with an integrity check over the public key. PVACMS accepts the service ticket with
    its keytab, checks that the principal matches the name and organization in the request and
    that the public key arrived intact, and issues the certificate in the ``VALID`` state.

This guide builds on the ``spva_std`` image of the :ref:`quick_start_std`, which has a PVACMS and
the users ``pvacms``, ``admin``, ``softioc`` and ``client``. You run a Kerberos key distribution
center in the container, give the users Kerberos principals, and give PVACMS a keytab so that it
can verify the certificate requests that ``authnkrb`` sends. The steps follow the
``example/docker/spva_krb`` directory of pvxs-cms.

See :ref:`secure_pvaccess` for general documentation on Secure PVAccess.

Other Quick Start Guides:

- :ref:`quick_start`
- :ref:`quick_start_std`
- :ref:`quick_start_ldap`

|learn| You will learn:
******************************

- :ref:`Run a Kerberos key distribution center in a container <spva_qs_krb_kdc>`
- :ref:`Export a keytab for PVACMS <spva_qs_krb_pvacms>`
- :ref:`Build pvxs-cms with the Kerberos authenticator <spva_qs_krb_build>`
- :ref:`Create certificates with the Kerberos authenticator <spva_qs_krb_server>`
- :ref:`Connect a Kerberos client to a Secure PVAccess server <spva_qs_krb_client>`

|pre-packaged|\Prepackaged
******************************

To try a prepackaged environment, open three terminals.

|1| Load image
------------------------------

- |terminal|\¹
- Start a container from the prepackaged image, which has Secure PVAccess, the Kerberos
  authenticator and four users:

.. code-block:: shell

    docker run -it --name spva_krb ghcr.io/slac-epics/spva_krb:latest

``supervisord`` starts the key distribution center (``krb5-kdc``), the administration server
(``krb5-admin-server``) and PVACMS (``pvacms``).

|2| Service
------------------------------

- |terminal|\²
- Read the ``Issuer SKID`` that PVACMS printed when it started:

.. code-block:: shell

    docker exec spva_krb grep 'Issuer SKID' /var/log/supervisor/pvacms.out.log

.. code-block:: console

    | Issuer SKID                           : a63069fad41ee40ae04a54554d952755ba38997b

- Sign in as the ``softioc`` service account:

.. code-block:: shell

    docker exec -it --user softioc spva_krb /bin/bash

- Get a Kerberos ticket. Enter ``secret`` when prompted for the password:

.. code-block:: shell

    kinit

- Name the certificate authority to trust, using the ``Issuer SKID`` your PVACMS printed, and
  create a server certificate:

.. code-block:: shell

    export EPICS_PVA_AUTH_ISSUER=a63069fad41ee40ae04a54554d952755ba38997b
    authnkrb -u server

.. code-block:: console

    Keychain file created   : /home/softioc/.config/pva/1.5/server.p12
    Certificate identifier  : a63069fa:<serial>
    Primary Root CA         : CN=EPICS Root Certificate Authority, OU=EPICS Certificate Authority, O=certs.epics.org, C=US

- Check the certificate:

.. code-block:: shell

    pvxcert -f ~/.config/pva/1.5/server.p12

.. code-block:: console

    Certificate Details:
    ============================================

    Certificate ID : a63069fa:<serial>
    Entity Subject : CN=softioc, O=EPICS.ORG
    Issuer Subject : CN=EPICS Root Certificate Authority, OU=EPICS Certificate Authority, O=certs.epics.org, C=US
    Valid From     : 2026-08-01 10:31:21 UTC
    Expires On     : 2027-02-01 10:31:21 UTC
    --------------------------------------------
    Primary Root CA         : CN=EPICS Root Certificate Authority, OU=EPICS Certificate Authority, O=certs.epics.org, C=US

    Certificate Status:
    ============================================
    Certificate ID: a63069fa:<serial>
    Status        : VALID
    Status Issued : 2026-08-01 10:32:05 UTC
    Status Expires: 2026-08-01 11:02:05 UTC
    --------------------------------------------

|3| Client
------------------------------

- |terminal|\³
- Sign in as a Secure PVAccess client:

.. code-block:: shell

    docker exec -it --user client spva_krb /bin/bash

- Get a Kerberos ticket. Enter ``secret`` when prompted for the password:

.. code-block:: shell

    kinit

- Name the same certificate authority and create a client certificate:

.. code-block:: shell

    export EPICS_PVA_AUTH_ISSUER=a63069fad41ee40ae04a54554d952755ba38997b
    authnkrb

.. code-block:: console

    Keychain file created   : /home/client/.config/pva/1.5/client.p12
    Certificate identifier  : a63069fa:<serial>
    Primary Root CA         : CN=EPICS Root Certificate Authority, OU=EPICS Certificate Authority, O=certs.epics.org, C=US

- Check the certificate:

.. code-block:: shell

    pvxcert -f ~/.config/pva/1.5/client.p12

.. code-block:: console

    Certificate Details:
    ============================================

    Certificate ID : a63069fa:<serial>
    Entity Subject : CN=client, O=EPICS.ORG
    Issuer Subject : CN=EPICS Root Certificate Authority, OU=EPICS Certificate Authority, O=certs.epics.org, C=US
    Valid From     : 2026-08-01 10:35:48 UTC
    Expires On     : 2027-02-01 10:35:48 UTC
    --------------------------------------------
    Primary Root CA         : CN=EPICS Root Certificate Authority, OU=EPICS Certificate Authority, O=certs.epics.org, C=US

    Certificate Status:
    ============================================
    Certificate ID: a63069fa:<serial>
    Status        : VALID
    Status Issued : 2026-08-01 10:36:30 UTC
    Status Expires: 2026-08-01 11:06:30 UTC
    --------------------------------------------

|4| Start the IOC
------------------------------

- |terminal|\²
- Start the IOC:

.. code-block:: shell

    softIocPVX \
        -m user=test,N=tst,P=tst \
        -d ${PROJECT_HOME}/pvxs/test/testioc.db \
        -d ${PROJECT_HOME}/pvxs/test/testiocg.db \
        -d ${PROJECT_HOME}/pvxs/test/image.db \
        -G ${PROJECT_HOME}/pvxs/test/image.json \
        -a ${PROJECT_HOME}/pvxs/test/testioc.tls.acf

The IOC starts and shows the ``epics>`` prompt. PVACMS already listens on ports 5075 and 5076
in this container, so the IOC warns ``Server unable to bind TCP port 5075`` and
``Server unable to bind TLS port 5076`` and listens on other ports.

|5| Get PV value
------------------------------

- |terminal|\³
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
    # TLS x509:a63069fa:<serial>:EPICS Root Certificate Authority/softioc@<address>:<port>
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
- the server proved its identity with the X.509 certificate ``a63069fa:<serial>``, the one
  that ``authnkrb -u server`` created,
- the certificate authority ``EPICS Root Certificate Authority`` vouches for that certificate,
  and
- the common name of the server's certificate is ``softioc``, and the server listens at
  ``<address>:<port>``.

|step-by-step| Step-By-Step
********************************

``authnkrb`` and the Kerberos verifier in PVACMS read these settings:

.. list-table::
   :header-rows: 1
   :widths: 26 16 14 18 26

   * - Environment variable
     - Option
     - Read by
     - Default
     - Description
   * - ``EPICS_PVA_AUTH_ISSUER``
     - ``-i``, ``--issuer``
     - ``authnkrb``
     - none
     - The ``Issuer SKID`` of the PVACMS to trust. The first request from a keychain that holds
       no certificate authority needs it.
   * - ``EPICS_PVA_AUTH_CERT_VALIDITY_MINS``
     - ``-t``, ``--time``
     - ``authnkrb``
     - the PVACMS default
     - How long the certificate is valid, for example ``30`` (minutes) or ``1d``.
   * - ``EPICS_AUTH_KRB_VALIDATOR_SERVICE``
     - ``--krb-validator``
     - ``authnkrb``, ``pvacms``
     - ``pvacms``
     - The PVACMS service name. The service principal is this name followed by
       ``/cluster@<realm>``, for example ``pvacms/cluster@EPICS.ORG``.
   * - ``EPICS_AUTH_KRB_REALM``
     - ``--krb-realm``
     - ``authnkrb``, ``pvacms``
     - ``authnkrb``: the realm of your ticket. ``pvacms``: ``EPICS.ORG``.
     - The Kerberos realm.
   * - ``KRB5_KTNAME``, or ``KRB5_CLIENT_KTNAME`` if that is not set
     - ``--krb-keytab``
     - ``pvacms``
     - none
     - The keytab that holds the key of the PVACMS service principal, for example
       ``/home/pvacms/.config/krb5/pvacms.keytab``.

|step| Docker image
------------------------------------------

|1| Use the ``spva_std`` image
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

- |terminal|\¹
- Start a container from ``spva_std``, the image that ``spva_krb`` is built on. The final
  ``/bin/bash`` replaces the image's command, so PVACMS does not start yet. Run the commands in
  this terminal as ``root``, the container's default user.

.. code-block:: shell

    docker run -it --name spva_krb ghcr.io/slac-epics/spva_std:latest /bin/bash

.. _spva_qs_krb_kdc:

|step| Kerberos key distribution center
------------------------------------------

Run a Kerberos key distribution center and administration server in the container, so that you
can try the Kerberos authenticator before you use it on your network.

|1| Install prerequisites
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Install the key distribution center, the administration server, and the Kerberos development
library that ``authnkrb`` and PVACMS are built against:

.. code-block:: shell

    apt-get update && \
    apt-get -y install \
            --no-install-recommends \
            krb5-admin-server \
            krb5-kdc \
            libkrb5-dev

|2| Configure the key distribution center
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

- Define the realm ``EPICS.ORG`` and the ports its services listen on:

.. code-block:: shell

    cat > /etc/krb5kdc/kdc.conf <<EOF
    [kdcdefaults]
    kdc_ports = 88,750
    kdc_tcp_ports = 88
    kadmind_port = 749
    kpasswd_port = 464

    [realms]
        EPICS.ORG = {
            dict_file = /etc/krb5kdc/badpass.txt
            kdc_ports = 88,750
            kdc_tcp_ports = 88
            kadmind_port = 749
            kpasswd_port = 464
        }

    [logging]
    default = FILE:/var/log/krb5kdc.log
    admin_server = FILE:/var/log/kadmin.log
    EOF

- Give ``admin@EPICS.ORG`` all administration rights:

.. code-block:: shell

    cat > /etc/krb5kdc/kadm5.acl <<EOF
    admin@EPICS.ORG *
    EOF

- Create the password dictionary that ``kdc.conf`` names:

.. code-block:: shell

    cat > /etc/krb5kdc/badpass.txt <<EOF
    password
    123456
    letmein
    admin
    kerberos
    EOF

|3| Configure Kerberos clients
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Set the default realm ``EPICS.ORG``, find its key distribution center and administration server
on this host, and ask for tickets that last 24 hours:

.. code-block:: shell

    cat > /etc/krb5.conf <<EOF
    [libdefaults]
    default_realm = EPICS.ORG
    dns_lookup_kdc = false
    dns_lookup_realm = false
    dns_canonicalize_hostname = false
    forwardable = yes
    proxiable = yes
    ticket_lifetime = 24h
    renew_lifetime = 7d

    [realms]
    EPICS.ORG = {
        kdc = localhost:88
        admin_server = localhost:749
        kpasswd_server = localhost:464
        default_domain = epics.org
    }

    [domain_realm]
        .epics.org = EPICS.ORG
        epics.org = EPICS.ORG
    EOF

|4| Create the principals
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

- Create the Kerberos database with the master password ``secret``:

.. code-block:: shell

    kdb5_util create -s -P secret

- Create the principals ``admin``, ``softioc`` and ``client`` with the password ``secret``, and
  the PVACMS service principal ``pvacms/cluster@EPICS.ORG`` with a random key:

.. code-block:: shell

    kadmin.local -q 'addprinc -pw secret -allow_svr admin' && \
    kadmin.local -q 'addprinc -randkey pvacms/cluster@EPICS.ORG' && \
    kadmin.local -q 'addprinc -pw secret -allow_svr softioc' && \
    kadmin.local -q 'addprinc -pw secret client'

.. _spva_qs_krb_pvacms:

|5| Export the PVACMS keytab
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Write the key of ``pvacms/cluster@EPICS.ORG`` to a keytab that only the ``pvacms`` user can
read. PVACMS uses it to accept the service tickets that ``authnkrb`` sends.

.. code-block:: shell

    mkdir -p /home/pvacms/.config/krb5/
    kadmin.local -q 'ktadd -k /home/pvacms/.config/krb5/pvacms.keytab pvacms/cluster@EPICS.ORG' && \
    chown pvacms:pvacms /home/pvacms/.config/krb5/pvacms.keytab && \
    chmod 600 /home/pvacms/.config/krb5/pvacms.keytab

|step| PVACMS with the Kerberos authenticator
------------------------------------------------

|1| Configure PVACMS
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

PVACMS reads the keytab location from ``KRB5_KTNAME``, the variable the Kerberos library
defines, and the realm from ``EPICS_AUTH_KRB_REALM``.

- Set them in the shell of the ``pvacms`` user:

.. code-block:: shell

    cat > /home/pvacms/.spva_krb_bashrc <<EOF
    export KRB5_KTNAME=/home/pvacms/.config/krb5/pvacms.keytab
    export KRB5_CLIENT_KTNAME=/home/pvacms/.config/krb5/pvacms.keytab
    export EPICS_AUTH_KRB_REALM=EPICS.ORG
    EOF
    echo "source ~/.spva_krb_bashrc" >> /home/pvacms/.bashrc

- Set them for the PVACMS that ``supervisord`` runs:

.. code-block:: shell

    echo 'environment=KRB5_KTNAME="/home/pvacms/.config/krb5/pvacms.keytab",KRB5_CLIENT_KTNAME="/home/pvacms/.config/krb5/pvacms.keytab",EPICS_AUTH_KRB_REALM="EPICS.ORG"' >> /etc/supervisor/conf.d/pvacms.conf

.. _spva_qs_krb_build:

|2| Rebuild pvxs-cms
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Turn on the Kerberos authenticator in ``CONFIG_SITE.local`` and rebuild pvxs-cms.
``PVXS_ENABLE_KRB_AUTH = YES`` builds ``authnkrb`` and adds the Kerberos verifier to
``pvacms``.

.. code-block:: shell

    cd ${PROJECT_HOME}

    cat >> CONFIG_SITE.local <<EOF
    EVENT2_HAS_OPENSSL = YES
    PVXS_ENABLE_PVACMS = YES
    PVXS_ENABLE_KRB_AUTH = YES
    EOF

    cd pvxs-cms && \
    make distclean && make -j$(nproc) all

|3| Run the Kerberos services under ``supervisord``
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

- Run the administration server:

.. code-block:: shell

    cat > /etc/supervisor/conf.d/kadmind.conf <<EOF
    [program:krb5-admin-server]
    command=/usr/sbin/kadmind -nofork
    autostart=true
    autorestart=true
    stderr_logfile=/var/log/supervisor/kadmind.err.log
    stdout_logfile=/var/log/supervisor/kadmind.out.log
    EOF

- Run the key distribution center:

.. code-block:: shell

    cat > /etc/supervisor/conf.d/krb5kdc.conf <<EOF
    [program:krb5-kdc]
    command=/usr/sbin/krb5kdc -n
    autostart=true
    autorestart=true
    stderr_logfile=/var/log/supervisor/krb5kdc.err.log
    stdout_logfile=/var/log/supervisor/krb5kdc.out.log
    EOF

|4| Start the services
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Start the key distribution center, the administration server and PVACMS. ``supervisord`` stays
in the foreground.

.. code-block:: shell

    /usr/bin/supervisord -c /etc/supervisor/supervisord.conf

PVACMS writes its output to ``/var/log/supervisor/pvacms.out.log``. When it starts, it prints
this banner:

.. code-block:: console

    +=======================================+=======================================
    | EPICS Secure PVAccess Certificate Management Service v1.1.0
    +---------------------------------------+---------------------------------------
    | Certificate Database                  : /home/pvacms/.local/share/pva/1.5/certs.db
    | Certificate Authority                 : CN = EPICS Root Certificate Authority, OU = EPICS Certificate Authority, O = certs.epics.org, C = US
    | Issuer ID                             : a63069fa
    | Issuer SKID                           : a63069fad41ee40ae04a54554d952755ba38997b
    | Certificate Authority Keychain File   : /home/pvacms/.config/pva/1.5/cert_auth.p12
    | PVACMS Keychain File                  : /home/pvacms/.config/pva/1.5/pvacms.p12
    | PVACMS Access Control File            : /home/pvacms/.config/pva/1.5/pvacms.acf
    +---------------------------------------+---------------------------------------
    | PVACMS Service Running                |
    +=======================================+=======================================

- |terminal|\²
- In a second terminal, read the ``Issuer SKID`` from the log. Each user names it in their
  first certificate request:

.. code-block:: shell

    docker exec spva_krb grep 'Issuer SKID' /var/log/supervisor/pvacms.out.log

.. code-block:: console

    | Issuer SKID                           : a63069fad41ee40ae04a54554d952755ba38997b

Your PVACMS has its own certificate authority, so use the value it prints.

.. _spva_qs_krb_server:

|step| Run the IOC
------------------------------------------

|1| Sign in as ``softioc``
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

- |terminal|\²

.. code-block:: shell

    docker exec -it --user softioc spva_krb /bin/bash

|2| Get a Kerberos ticket
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Get a ticket for ``softioc@EPICS.ORG``. Enter ``secret`` when prompted for the password:

.. code-block:: shell

    kinit

|3| Get a certificate
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

- Name the certificate authority to trust, using the ``Issuer SKID`` your PVACMS printed.
  Without it, ``authnkrb`` refuses the first request with ``No trusted issuer available``.
  Later requests from the same keychain don't need it, because the keychain holds the
  certificate authority.

.. code-block:: shell

    export EPICS_PVA_AUTH_ISSUER=a63069fad41ee40ae04a54554d952755ba38997b

- Create a server certificate. ``authnkrb -u server`` writes the keychain that
  ``EPICS_PVAS_TLS_KEYCHAIN`` names, which the image sets to
  ``${XDG_CONFIG_HOME}/pva/1.5/server.p12``:

.. code-block:: shell

    authnkrb -u server

.. code-block:: console

    Keychain file created   : /home/softioc/.config/pva/1.5/server.p12
    Certificate identifier  : a63069fa:<serial>
    Primary Root CA         : CN=EPICS Root Certificate Authority, OU=EPICS Certificate Authority, O=certs.epics.org, C=US

The ``Primary Root CA`` line names the certificate authority that the new keychain trusts.

|4| Check the certificate
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: shell

    pvxcert -f ~/.config/pva/1.5/server.p12

.. code-block:: console

    Certificate Details:
    ============================================

    Certificate ID : a63069fa:<serial>
    Entity Subject : CN=softioc, O=EPICS.ORG
    Issuer Subject : CN=EPICS Root Certificate Authority, OU=EPICS Certificate Authority, O=certs.epics.org, C=US
    Valid From     : 2026-08-01 10:31:21 UTC
    Expires On     : 2027-02-01 10:31:21 UTC
    --------------------------------------------
    Primary Root CA         : CN=EPICS Root Certificate Authority, OU=EPICS Certificate Authority, O=certs.epics.org, C=US

    Certificate Status:
    ============================================
    Certificate ID: a63069fa:<serial>
    Status        : VALID
    Status Issued : 2026-08-01 10:32:05 UTC
    Status Expires: 2026-08-01 11:02:05 UTC
    --------------------------------------------

- The status is ``VALID`` without approval, because PVACMS verified your Kerberos ticket.
- The common name ``softioc`` and the organization ``EPICS.ORG`` come from your principal.
- ``Valid From`` is the time you ran ``authnkrb``.
- ``Expires On`` is six months later, the default validity PVACMS gives server certificates.
  Ask for another duration with ``-t``, or change the PVACMS default (see :ref:`pvacms`).
- The end of your ticket is the certificate's renew-by date, unless the certificate expires
  first. After it, PVACMS sets the status to ``PENDING_RENEWAL`` until the certificate is
  renewed. ``authnkrb -D`` stays running and renews the certificate when PVACMS asks; it needs
  a valid ticket at that time.

|5| Run the IOC
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: shell

    softIocPVX \
        -m user=test,N=tst,P=tst \
        -d ${PROJECT_HOME}/pvxs/test/testioc.db \
        -d ${PROJECT_HOME}/pvxs/test/testiocg.db \
        -d ${PROJECT_HOME}/pvxs/test/image.db \
        -G ${PROJECT_HOME}/pvxs/test/image.json \
        -a ${PROJECT_HOME}/pvxs/test/testioc.tls.acf

The IOC starts and shows the ``epics>`` prompt. PVACMS already listens on ports 5075 and 5076
in this container, so the IOC warns ``Server unable to bind TCP port 5075`` and
``Server unable to bind TLS port 5076`` and listens on other ports.

.. _spva_qs_krb_client:

|step| Secure PVAccess client
------------------------------------------

|1| Sign in as ``client``
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

- |terminal|\³

.. code-block:: shell

    docker exec -it --user client spva_krb /bin/bash

|2| Get a Kerberos ticket
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Get a ticket for ``client@EPICS.ORG``. Enter ``secret`` when prompted for the password:

.. code-block:: shell

    kinit

|3| Get a certificate
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Name the certificate authority to trust and create a client certificate. ``authnkrb`` writes the
keychain that ``EPICS_PVA_TLS_KEYCHAIN`` names, which the image sets to
``${XDG_CONFIG_HOME}/pva/1.5/client.p12``:

.. code-block:: shell

    export EPICS_PVA_AUTH_ISSUER=a63069fad41ee40ae04a54554d952755ba38997b
    authnkrb

.. code-block:: console

    Keychain file created   : /home/client/.config/pva/1.5/client.p12
    Certificate identifier  : a63069fa:<serial>
    Primary Root CA         : CN=EPICS Root Certificate Authority, OU=EPICS Certificate Authority, O=certs.epics.org, C=US

|4| Check the certificate
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: shell

    pvxcert -f ~/.config/pva/1.5/client.p12

.. code-block:: console

    Certificate Details:
    ============================================

    Certificate ID : a63069fa:<serial>
    Entity Subject : CN=client, O=EPICS.ORG
    Issuer Subject : CN=EPICS Root Certificate Authority, OU=EPICS Certificate Authority, O=certs.epics.org, C=US
    Valid From     : 2026-08-01 10:35:48 UTC
    Expires On     : 2027-02-01 10:35:48 UTC
    --------------------------------------------
    Primary Root CA         : CN=EPICS Root Certificate Authority, OU=EPICS Certificate Authority, O=certs.epics.org, C=US

    Certificate Status:
    ============================================
    Certificate ID: a63069fa:<serial>
    Status        : VALID
    Status Issued : 2026-08-01 10:36:30 UTC
    Status Expires: 2026-08-01 11:06:30 UTC
    --------------------------------------------

As for the server certificate, the common name ``client`` and the organization ``EPICS.ORG``
come from your principal, ``Expires On`` is six months after ``Valid From`` by default, and the
end of your ticket is the renew-by date.

|5| Test TLS client operations
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: shell

    pvxget -F tree test:structExample

.. code-block:: console

    test:structExample
    ...

- Show that the connection uses TLS:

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
    # TLS x509:a63069fa:<serial>:EPICS Root Certificate Authority/softioc@<address>:<port>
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

  The line that starts with ``# TLS`` shows that the connection uses TLS, that the server
  proved its identity with its X.509 certificate ``a63069fa:<serial>``, that the certificate
  authority ``EPICS Root Certificate Authority`` vouches for that certificate, and that the
  server's common name is ``softioc``.
