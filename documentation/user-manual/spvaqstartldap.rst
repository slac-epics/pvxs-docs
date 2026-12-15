.. _quick_start_ldap:

|guide| Quick Start LDAP
===============================

This section contains a Quick Start |guide| for the Secure PVAccess *LDAP Authenticator*.

    The LDAP authenticator, ``authnldap``, creates an X.509 certificate for a user of a
    Lightweight Directory Access Protocol (LDAP) directory.

    It signs in to the directory as you, with your password, and stores the public key of your
    key pair in your directory entry, in the attribute ``epicsPublicKey``. It then signs the
    certificate creation request with the private key and sends it to PVACMS. PVACMS reads the
    public key from your entry and verifies the signature. A valid signature shows that you hold
    the private key that belongs to the entry, and PVACMS issues the certificate in the
    ``VALID`` state.

    The certificate's common name is your username and its organization is your organization,
    for example ``CN=softioc, O=epics.org``. ``authnldap`` finds your entry from the two:
    ``uid=softioc,ou=People,dc=epics,dc=org``, with one ``dc`` component for each dot-separated
    part of the organization. The certificate has no organizational unit and no country.

    ``authnldap`` signs in over an unencrypted ``ldap://`` connection, so the network carries
    your password in clear text.

Use the LDAP authenticator when your users sign in to the directory with a password. If your site
authenticates users with Kerberos and keeps only profile information, such as groups and contact
details, in the directory, use the Kerberos authenticator instead (see :ref:`quick_start_krb`).

This guide builds on the ``spva_std`` image of the :ref:`quick_start_std`, which has a PVACMS and
the users ``pvacms``, ``admin``, ``softioc`` and ``client``. You run an LDAP server in the
container, load the users into the directory, and add the schema that holds each user's public
key. The steps follow the ``example/docker/spva_ldap`` directory of pvxs-cms.

See :ref:`secure_pvaccess` for general documentation on Secure PVAccess.

Other Quick Start Guides:

- :ref:`quick_start`
- :ref:`quick_start_std`
- :ref:`quick_start_krb`

|learn| You will learn:
******************************

- :ref:`Run an LDAP server in a container <spva_qs_ldap_srv>`
- :ref:`Add the schema that holds each user's public key <spva_qs_ldap_pvacms>`
- :ref:`Build pvxs-cms with the LDAP authenticator <spva_qs_ldap_build>`
- :ref:`Create certificates with the LDAP authenticator <spva_qs_ldap_server>`
- :ref:`Connect an LDAP client to a Secure PVAccess server <spva_qs_ldap_client>`

|pre-packaged|\Prepackaged
*********************************

To try a prepackaged environment, open three terminals.

|1| Load image
------------------------------

- |terminal|\¹
- Start a container from the prepackaged image, which has Secure PVAccess, the LDAP
  authenticator and four users:

.. code-block:: shell

    docker run -it --name spva_ldap ghcr.io/slac-epics/spva_ldap:latest

``supervisord`` starts the LDAP server (``ldap``), PVACMS (``pvacms``) and the System Security
Services Daemon (``sssd``).

|2| Service
------------------------------

- |terminal|\²
- Read the ``Issuer SKID`` that PVACMS printed when it started:

.. code-block:: shell

    docker exec spva_ldap grep 'Issuer SKID' /var/log/supervisor/pvacms.out.log

.. code-block:: console

    | Issuer SKID                           : a63069fad41ee40ae04a54554d952755ba38997b

- Sign in as the ``softioc`` service account:

.. code-block:: shell

    docker exec -it --user softioc spva_ldap /bin/bash

- Name the certificate authority to trust, using the ``Issuer SKID`` your PVACMS printed, and
  create a server certificate. Enter ``secret`` when prompted for the password:

.. code-block:: shell

    export EPICS_PVA_AUTH_ISSUER=a63069fad41ee40ae04a54554d952755ba38997b
    authnldap -u server

.. code-block:: console

    Enter password for softioc@epics.org:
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
    Entity Subject : CN=softioc, O=epics.org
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

    docker exec -it --user client spva_ldap /bin/bash

- Name the same certificate authority and create a client certificate. Enter ``secret`` when
  prompted for the password:

.. code-block:: shell

    export EPICS_PVA_AUTH_ISSUER=a63069fad41ee40ae04a54554d952755ba38997b
    authnldap

.. code-block:: console

    Enter password for client@epics.org:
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
    Entity Subject : CN=client, O=epics.org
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
  that ``authnldap -u server`` created,
- the certificate authority ``EPICS Root Certificate Authority`` vouches for that certificate,
  and
- the common name of the server's certificate is ``softioc``, and the server listens at
  ``<address>:<port>``.

|step-by-step| Step-By-Step
********************************

``authnldap`` and the LDAP verifier in PVACMS read these settings:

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
     - ``authnldap``
     - none
     - The ``Issuer SKID`` of the PVACMS to trust. The first request from a keychain that holds
       no certificate authority needs it.
   * - ``EPICS_PVA_AUTH_NAME``, or ``EPICS_PVAS_AUTH_NAME`` for server certificates
     - ``-n``, ``--name``
     - ``authnldap``
     - your account name
     - Your username: the ``uid`` of your directory entry and the certificate's common name.
   * - ``EPICS_PVA_AUTH_ORGANIZATION``, or ``EPICS_PVAS_AUTH_ORGANIZATION`` for server
       certificates
     - ``-o``, ``--organization``
     - ``authnldap``
     - the host name
     - Your organization, for example ``epics.org``: the ``dc`` components of your directory
       entry and the certificate's organization.
   * - none
     - ``-p``, ``--password``
     - ``authnldap``
     - none
     - Your directory password. Without it, ``authnldap`` prompts for it.
   * - ``EPICS_PVA_AUTH_CERT_VALIDITY_MINS``
     - ``-t``, ``--time``
     - ``authnldap``
     - the PVACMS default
     - How long the certificate is valid, for example ``30`` (minutes) or ``1d``.
   * - ``EPICS_AUTH_LDAP_HOST``
     - ``--ldap-host``
     - ``authnldap``, ``pvacms``
     - ``localhost``
     - The LDAP server.
   * - ``EPICS_AUTH_LDAP_PORT``
     - ``--ldap-port``
     - ``authnldap``, ``pvacms``
     - ``389``
     - The LDAP server port.

|step| Docker image
------------------------------------------

|1| Use the ``spva_std`` image
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

- |terminal|\¹
- Start a container from ``spva_std``, the image that ``spva_ldap`` is built on. The final
  ``/bin/bash`` replaces the image's command, so PVACMS does not start yet. Run the commands in
  this terminal as ``root``, the container's default user.

.. code-block:: shell

    docker run -it --name spva_ldap ghcr.io/slac-epics/spva_std:latest /bin/bash

.. _spva_qs_ldap_srv:

|step| LDAP server
------------------------------------------

Run an LDAP server in the container, so that you can try the LDAP authenticator before you use it
on your network.

|1| Install prerequisites
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

- Answer the ``slapd`` package questions in advance: the domain ``epics.org``, the organization
  ``EPICS``, the administrator password ``secret`` and the ``MDB`` back end:

.. code-block:: shell

    export PROJECT_HOME=/opt/epics
    export DEBIAN_FRONTEND=noninteractive

    echo "slapd slapd/no_configuration boolean false" | debconf-set-selections && \
    echo "slapd slapd/domain string epics.org" | debconf-set-selections && \
    echo "slapd shared/organization string EPICS" | debconf-set-selections && \
    echo "slapd slapd/password1 password secret" | debconf-set-selections && \
    echo "slapd slapd/password2 password secret" | debconf-set-selections && \
    echo "slapd slapd/backend string MDB" | debconf-set-selections && \
    echo "slapd slapd/purge_database boolean true" | debconf-set-selections && \
    echo "slapd slapd/move_old_database boolean true" | debconf-set-selections

- Install the OpenLDAP server and tools, the System Security Services Daemon, and the LDAP
  development library that ``authnldap`` and PVACMS are built against:

.. code-block:: shell

    apt-get update && \
    apt-get install -y --no-install-recommends \
        slapd \
        ldap-utils \
        sssd \
        libldap2-dev \
        libnss-sss \
        libpam-sss && \
    rm -rf /var/lib/apt/lists/*

|2| Configure the LDAP server
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Remove the default configuration and configure ``slapd`` again from your answers:

.. code-block:: shell

    rm -rf /etc/ldap/slapd.d && \
    dpkg-reconfigure -f noninteractive slapd

.. _spva_qs_ldap_pvacms:

|3| Add the EPICS schema
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

- Define the attribute ``epicsPublicKey``, which holds a user's public key, and the auxiliary
  object class ``epicsAuxiliary``, which lets an entry carry it:

.. code-block:: shell

    cat > /tmp/epics-schema.ldif <<EOF
    dn: cn=epics,cn=schema,cn=config
    objectClass: olcSchemaConfig
    cn: epics
    olcAttributeTypes: ( 1.3.6.1.4.1.99999.1
        NAME 'epicsPublicKey'
        DESC 'Public key EPICS Agents'
        EQUALITY caseExactMatch
        SUBSTR caseExactSubstringsMatch
        SYNTAX 1.3.6.1.4.1.1466.115.121.1.15
        SINGLE-VALUE )
    olcObjectClasses: ( 1.3.6.1.4.1.99999.2
        NAME 'epicsAuxiliary'
        DESC 'Auxiliary object class to allow storage of a public key'
        SUP top
        AUXILIARY
        MAY ( epicsPublicKey ) )
    EOF

- Let each user write their own ``epicsPublicKey`` and let anyone read it. ``authnldap`` writes
  it while signed in as the user, and PVACMS reads it without signing in:

.. code-block:: shell

    cat > /tmp/epics-acl.ldif <<EOF
    dn: olcDatabase={1}mdb,cn=config
    changetype: modify
    add: olcAccess
    olcAccess: {0}to attrs=epicsPublicKey by self write by users read by anonymous read
    EOF

- Start ``slapd`` in the background, wait until it answers, load both files, and stop it:

.. code-block:: shell

    mkdir -p /run/slapd && chown openldap:openldap /run/slapd
    /usr/sbin/slapd -h "ldap:/// ldapi:///" -u openldap -d 256 >/tmp/slapd.log 2>&1 &
    SLAPD_PID=$!
    for i in $(seq 1 60); do
        ldapsearch -Y EXTERNAL -H ldapi:/// -b cn=config -s base 1.1 >/dev/null 2>&1 && break
        sleep 0.5
    done
    ldapadd    -Y EXTERNAL -H ldapi:/// -f /tmp/epics-schema.ldif
    ldapmodify -Y EXTERNAL -H ldapi:/// -f /tmp/epics-acl.ldif
    kill $SLAPD_PID
    wait $SLAPD_PID 2>/dev/null || true
    rm -f /tmp/epics-schema.ldif /tmp/epics-acl.ldif /tmp/slapd.log

|4| Load the users
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

- Create the base entries, the users ``admin``, ``pvacms``, ``softioc`` and ``client`` with the
  password ``secret``, a group for each user, and the groups ``users``, ``servers``,
  ``clients`` and ``services``:

.. code-block:: shell

    cat > /tmp/ldap-data.ldif <<EOF
    dn: dc=epics,dc=org
    objectClass: dcObject
    objectClass: organization
    dc: epics
    o: EPICS

    # Base organizational units
    dn: ou=People,dc=epics,dc=org
    objectClass: organizationalUnit
    ou: People

    dn: ou=Groups,dc=epics,dc=org
    objectClass: organizationalUnit
    ou: Groups

    # Create users
    dn: uid=admin,dc=epics,dc=org
    objectClass: inetOrgPerson
    objectClass: posixAccount
    objectClass: shadowAccount
    objectClass: epicsAuxiliary
    cn: admin
    sn: admin
    uid: admin
    uidNumber: 1001
    gidNumber: 1001
    homeDirectory: /home/admin
    loginShell: /bin/bash
    userPassword: {SSHA}rDsYFPnFI8zidqcImBer6BGBULvgxjo0
    # epicsPublicKey: <base64-encoded public key string>

    dn: uid=pvacms,ou=People,dc=epics,dc=org
    objectClass: inetOrgPerson
    objectClass: posixAccount
    objectClass: shadowAccount
    objectClass: epicsAuxiliary
    cn: pvacms
    sn: pvacms
    uid: pvacms
    uidNumber: 1002
    gidNumber: 1002
    homeDirectory: /home/pvacms
    loginShell: /bin/bash
    userPassword: {SSHA}rDsYFPnFI8zidqcImBer6BGBULvgxjo0
    # epicsPublicKey: <base64-encoded public key string>

    dn: uid=softioc,ou=People,dc=epics,dc=org
    objectClass: inetOrgPerson
    objectClass: posixAccount
    objectClass: shadowAccount
    objectClass: epicsAuxiliary
    cn: softioc
    sn: softioc
    uid: softioc
    uidNumber: 1003
    gidNumber: 1003
    homeDirectory: /home/softioc
    loginShell: /bin/bash
    userPassword: {SSHA}rDsYFPnFI8zidqcImBer6BGBULvgxjo0
    # epicsPublicKey: <base64-encoded public key string>

    dn: uid=client,ou=People,dc=epics,dc=org
    objectClass: inetOrgPerson
    objectClass: posixAccount
    objectClass: shadowAccount
    objectClass: epicsAuxiliary
    cn: client
    sn: client
    uid: client
    uidNumber: 1004
    gidNumber: 1004
    homeDirectory: /home/client
    loginShell: /bin/bash
    userPassword: {SSHA}rDsYFPnFI8zidqcImBer6BGBULvgxjo0
    # epicsPublicKey: <base64-encoded public key string>

    # Create groups and add members
    dn: cn=admin,ou=Groups,dc=epics,dc=org
    objectClass: posixGroup
    cn: admin
    gidNumber: 1001
    memberUid: admin

    dn: cn=pvacms,ou=Groups,dc=epics,dc=org
    objectClass: posixGroup
    cn: pvacms
    gidNumber: 1002
    memberUid: pvacms

    dn: cn=softioc,ou=Groups,dc=epics,dc=org
    objectClass: posixGroup
    cn: softioc
    gidNumber: 1003
    memberUid: softioc

    dn: cn=client,ou=Groups,dc=epics,dc=org
    objectClass: posixGroup
    cn: client
    gidNumber: 1004
    memberUid: client

    dn: cn=users,ou=Groups,dc=epics,dc=org
    objectClass: groupOfUniqueNames
    cn: users
    uniqueMember: uid=admin,ou=People,dc=epics,dc=org
    uniqueMember: uid=client,ou=People,dc=epics,dc=org

    dn: cn=servers,ou=Groups,dc=epics,dc=org
    objectClass: groupOfUniqueNames
    cn: servers
    uniqueMember: uid=softioc,ou=People,dc=epics,dc=org
    uniqueMember: uid=pvacms,ou=People,dc=epics,dc=org

    dn: cn=clients,ou=Groups,dc=epics,dc=org
    objectClass: groupOfUniqueNames
    cn: clients
    uniqueMember: uid=softioc,ou=People,dc=epics,dc=org
    uniqueMember: uid=client,ou=People,dc=epics,dc=org

    dn: cn=services,ou=Groups,dc=epics,dc=org
    objectClass: groupOfUniqueNames
    cn: services
    uniqueMember: uid=pvacms,ou=People,dc=epics,dc=org
    EOF

``authnldap`` looks for ``uid=<name>,ou=People,dc=epics,dc=org``, so it finds ``pvacms``,
``softioc`` and ``client``. The ``admin`` entry is outside ``ou=People``.

- Replace the database contents with these entries, give the database files to the
  ``openldap`` user, and remove the file:

.. code-block:: shell

    rm -rf /var/lib/ldap/* && \
    slapadd -l /tmp/ldap-data.ldif && \
    chown -R openldap:openldap /var/lib/ldap && \
    rm -f /tmp/ldap-data.ldif

|5| Configure the System Security Services Daemon (optional)
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

``authnldap`` and PVACMS connect to the directory themselves and don't need this step. It makes
the directory the identity provider of ``sssd`` and lets the system look up users and groups
through it.

- Configure ``sssd``:

.. code-block:: shell

    cat > /etc/sssd/sssd.conf <<EOF
    [sssd]
    services = nss, pam
    domains = epics
    config_file_version = 2

    [domain/epics]
    id_provider = ldap
    auth_provider = ldap
    ldap_uri = ldap://localhost
    ldap_search_base = dc=epics,dc=org
    # leave these unset for anonymous access.
    ldap_default_bind_dn =
    ldap_default_authtok =

    # Cache credentials so that user information is available even if LDAP temporarily becomes unavailable.
    cache_credentials = True

    # If a user entry does not specify a home directory, use this pattern.
    fallback_homedir = /home/%u

    # Use the RFC2307 schema for standard POSIX attributes.
    ldap_schema = rfc2307

    # enable enumeration (listing all users) for testing.
    enumerate = True

    debug_level = 0
    EOF

- Make the configuration readable by ``root`` only:

.. code-block:: shell

    chmod 600 /etc/sssd/sssd.conf && \
    chown root:root /etc/sssd/sssd.conf

- Look up the ``passwd``, ``group`` and ``shadow`` databases through ``sssd`` after the local
  files:

.. code-block:: shell

    sed -i 's/^passwd:.*/passwd:         files sss/' /etc/nsswitch.conf && \
    sed -i 's/^group:.*/group:           files sss/' /etc/nsswitch.conf && \
    sed -i 's/^shadow:.*/shadow:         files sss/' /etc/nsswitch.conf

|step| PVACMS with the LDAP authenticator
------------------------------------------

.. _spva_qs_ldap_build:

|1| Rebuild pvxs-cms
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Turn on the LDAP authenticator in ``CONFIG_SITE.local`` and rebuild pvxs-cms.
``PVXS_ENABLE_LDAP_AUTH = YES`` builds ``authnldap`` and adds the LDAP verifier to ``pvacms``.
PVACMS needs no other setting here: it reads public keys from ``localhost`` port ``389``, its
default, where ``slapd`` listens.

.. code-block:: shell

    cd ${PROJECT_HOME}

    cat >> CONFIG_SITE.local <<EOF
    EVENT2_HAS_OPENSSL = YES
    PVXS_ENABLE_PVACMS = YES
    PVXS_ENABLE_LDAP_AUTH = YES
    EOF

    cd pvxs-cms && \
    make distclean && make -j$(nproc) all

|2| Run the LDAP services under ``supervisord``
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

- Run the LDAP server:

.. code-block:: shell

    cat > /etc/supervisor/conf.d/ldap.conf <<EOF
    [program:ldap]
    command=/usr/sbin/slapd -h "ldap:///" -d 1
    autostart=true
    autorestart=true
    stdout_logfile=/var/log/supervisor/ldap.out.log
    stderr_logfile=/var/log/supervisor/ldap.err.log
    EOF

- Run ``sssd``:

.. code-block:: shell

    cat > /etc/supervisor/conf.d/sssd.conf <<EOF
    [program:sssd]
    command=/usr/sbin/sssd -i
    autostart=true
    autorestart=true
    stdout_logfile=/var/log/supervisor/sssd.out.log
    stderr_logfile=/var/log/supervisor/sssd.err.log
    EOF

|3| Start the services
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Start the LDAP server, PVACMS and ``sssd``. ``supervisord`` stays in the foreground.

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

    docker exec spva_ldap grep 'Issuer SKID' /var/log/supervisor/pvacms.out.log

.. code-block:: console

    | Issuer SKID                           : a63069fad41ee40ae04a54554d952755ba38997b

Your PVACMS has its own certificate authority, so use the value it prints.

.. _spva_qs_ldap_server:

|step| Run the IOC
------------------------------------------

|1| Sign in as ``softioc``
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

- |terminal|\²

.. code-block:: shell

    docker exec -it --user softioc spva_ldap /bin/bash

|2| Get a certificate
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

- Name the certificate authority to trust, using the ``Issuer SKID`` your PVACMS printed.
  Without it, ``authnldap`` refuses the first request with ``No trusted issuer available``.
  Later requests from the same keychain don't need it, because the keychain holds the
  certificate authority.

.. code-block:: shell

    export EPICS_PVA_AUTH_ISSUER=a63069fad41ee40ae04a54554d952755ba38997b

- Create a server certificate. Enter ``secret`` when prompted for the password.
  ``authnldap -u server`` signs in as ``uid=softioc,ou=People,dc=epics,dc=org``: the name is
  your account name, and the organization comes from ``EPICS_PVAS_AUTH_ORGANIZATION``, which the
  image sets to ``epics.org``. It writes the keychain that ``EPICS_PVAS_TLS_KEYCHAIN`` names,
  ``${XDG_CONFIG_HOME}/pva/1.5/server.p12``:

.. code-block:: shell

    authnldap -u server

.. code-block:: console

    Enter password for softioc@epics.org:
    Keychain file created   : /home/softioc/.config/pva/1.5/server.p12
    Certificate identifier  : a63069fa:<serial>
    Primary Root CA         : CN=EPICS Root Certificate Authority, OU=EPICS Certificate Authority, O=certs.epics.org, C=US

The ``Primary Root CA`` line names the certificate authority that the new keychain trusts.

|3| Check the directory entry
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Read the public key that ``authnldap`` stored in your entry. The ``epicsPublicKey`` attribute
holds the public key of your new keychain:

.. code-block:: shell

    ldapsearch -x -LLL -b "ou=People,dc=epics,dc=org" "(uid=softioc)" epicsPublicKey

|4| Check the certificate
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: shell

    pvxcert -f ~/.config/pva/1.5/server.p12

.. code-block:: console

    Certificate Details:
    ============================================

    Certificate ID : a63069fa:<serial>
    Entity Subject : CN=softioc, O=epics.org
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

- The status is ``VALID`` without approval, because PVACMS verified the request with the public
  key in your directory entry.
- The common name ``softioc`` is your account name, and the organization ``epics.org`` comes from
  ``EPICS_PVAS_AUTH_ORGANIZATION``.
- ``Valid From`` is the time you ran ``authnldap``.
- ``Expires On`` is six months later, the default validity PVACMS gives server certificates.
  Ask for another duration with ``-t``, or change the PVACMS default (see :ref:`pvacms`).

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

.. _spva_qs_ldap_client:

|step| Secure PVAccess client
------------------------------------------

|1| Sign in as ``client``
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

- |terminal|\³

.. code-block:: shell

    docker exec -it --user client spva_ldap /bin/bash

|2| Get a certificate
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Name the certificate authority to trust and create a client certificate. Enter ``secret`` when
prompted for the password. ``authnldap`` signs in as ``uid=client,ou=People,dc=epics,dc=org``,
with the organization from ``EPICS_PVA_AUTH_ORGANIZATION``, and writes the keychain that
``EPICS_PVA_TLS_KEYCHAIN`` names, ``${XDG_CONFIG_HOME}/pva/1.5/client.p12``:

.. code-block:: shell

    export EPICS_PVA_AUTH_ISSUER=a63069fad41ee40ae04a54554d952755ba38997b
    authnldap

.. code-block:: console

    Enter password for client@epics.org:
    Keychain file created   : /home/client/.config/pva/1.5/client.p12
    Certificate identifier  : a63069fa:<serial>
    Primary Root CA         : CN=EPICS Root Certificate Authority, OU=EPICS Certificate Authority, O=certs.epics.org, C=US

|3| Check the certificate
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: shell

    pvxcert -f ~/.config/pva/1.5/client.p12

.. code-block:: console

    Certificate Details:
    ============================================

    Certificate ID : a63069fa:<serial>
    Entity Subject : CN=client, O=epics.org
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

As for the server certificate, the common name ``client`` is your account name, the organization
``epics.org`` comes from ``EPICS_PVA_AUTH_ORGANIZATION``, and ``Expires On`` is six months after
``Valid From`` by default.

|4| Test TLS client operations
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
