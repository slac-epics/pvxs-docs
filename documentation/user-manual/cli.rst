.. _cli_tools:

|cli| Command Line Tools
=========================

SPVA provides command line tools from two packages: **pvxs** (basic PVA
operations and diagnostics) and **pvxs-cms** (certificate management, performance
benchmarking, and authenticators).  The tools below are listed by package.

After building, add the binary directories to your ``PATH``:

.. code-block:: shell

   EPICS_HOST_ARCH=$(epics-base/startup/EpicsHostArch)
   export PATH="$PWD/pvxs/bin/$EPICS_HOST_ARCH:$PATH"
   export PATH="$PWD/pvxs-cms/bin/$EPICS_HOST_ARCH:$PATH"

pvxs tools
----------

.. _pvxget:

|terminal| pvxget — Get a PV value
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Perform a one-shot GET on one or more PVs and print the result.

.. code-block:: text

   pvxget [options] [pvname ...]

   Options:
     -h        Show this message.
     -V        Print version and exit.
     -r <req>  pvRequest condition (e.g. "field(value)").
     -v        Make more noise.
     -d        Shorthand for $PVXS_LOG="pvxs.*=DEBUG".
     -w <sec>  Operation timeout in seconds.  Default 5.
     -# <cnt>  Maximum number of elements to print per array field.
               Set to 0 for unlimited.  Default 20.
     -F <fmt>  Output format: delta, tree.

Examples:

.. code-block:: shell

   # Get one PV
   pvxget MY:PV

   # Get a field subset
   pvxget -r 'field(value,alarm)' MY:PV

   # Get with timeout override
   pvxget -w 10 MY:PV

.. _pvxput:

|terminal| pvxput — Put a value to a PV
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Perform a one-shot PUT to a single PV.

.. code-block:: text

   pvxput [options] <pvname> [ <value> | <fld>=<value> ...]

   Options:
     -h        Show this message.
     -V        Print version and exit.
     -r <req>  pvRequest condition.
     -v        Make more noise.
     -d        Shorthand for $PVXS_LOG="pvxs.*=DEBUG".
     -w <sec>  Operation timeout in seconds.  Default 5.

Examples:

.. code-block:: shell

   # Put a scalar value
   pvxput MY:PV 3.14

   # Put a named field
   pvxput MY:PV value=3.14

.. _pvxmonitor:

|terminal| pvxmonitor — Monitor a PV
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Subscribe to one or more PVs and print each update.  Press Ctrl-C to stop.

.. code-block:: text

   pvxmonitor [options] [pvname ...]

   Options:
     -h        Show this message.
     -V        Print version and exit.
     -r <req>  pvRequest condition.
     -v        Make more noise.
     -d        Shorthand for $PVXS_LOG="pvxs.*=DEBUG".
     -# <cnt>  Maximum number of elements to print per array field.
               Set to 0 for unlimited.  Default 20.
     -F <fmt>  Output format: delta, tree.
     -w <sec>  Timeout for certificate status verification if configured.  Default 5.

Examples:

.. code-block:: shell

   # Monitor a PV
   pvxmonitor MY:PV

   # Monitor in tree format
   pvxmonitor -F tree MY:PV

.. _pvxinfo:

|terminal| pvxinfo — Introspect PV type
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Print the type structure of one or more PVs without subscribing to their
values.

.. code-block:: text

   pvxinfo [options] [pvname ...]

   Options:
     -h        Show this message.
     -V        Print version and exit.
     -v        Make more noise.
     -d        Shorthand for $PVXS_LOG="pvxs.*=DEBUG".
     -D        Print host troubleshooting information.
     -w <sec>  Operation timeout in seconds.  Default 5.

Examples:

.. code-block:: shell

   pvxinfo MY:PV

.. _pvxcall:

|terminal| pvxcall — RPC call
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Perform a one-shot PVAccess RPC call, sending a PVStructure as the
request argument.

.. code-block:: text

   pvxcall [options] <pvname> <fld>=<value> ...

   Options:
     -h        Show this message.
     -V        Print version and exit.
     -v        Make more noise.
     -d        Shorthand for $PVXS_LOG="pvxs.*=DEBUG".
     -w <sec>  Operation timeout in seconds.  Default 5.

Examples:

.. code-block:: shell

   # List the certificates waiting for approval, through the PVACMS listing call
   pvxcall CERT:LIST where="state:PENDING_APPROVAL"

.. _pvxlist:

|terminal| pvxlist — Discover servers and PVs
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Discover PVAccess servers on the network via beacon listening and/or
active broadcast.  Can also list PVs hosted by a server.

.. code-block:: text

   # Discover servers
   pvxlist [options]

   # List PVs hosted by servers at given addresses
   pvxlist [options] <IP[:Port] ...>

   # Server info
   pvxlist [options] -i <IP[:Port] ...>

   Options:
     -h        Show this message.
     -V        Print version and exit.
     -A        Active discovery mode (default).  Sends broadcast ping.
               Warning: Active discovery creates network traffic.
     -p        Passive discovery mode.  Only listen for Beacons.
     -i        Query server info.  Requires address(es).
     -v        Make more noise.
     -d        Shorthand for $PVXS_LOG="pvxs.*=DEBUG".
     -w <sec>  Operation timeout in seconds.  Default 5.
               '0' disables timeout — useful with -v.

Examples:

.. code-block:: shell

   # Monitor beacons to detect servers coming online/offline
   pvxlist -w 0 -v

   # List all PV names (warning: high network load)
   pvxlist $(pvxlist -w 5)

.. _pvxvct:

|terminal| pvxvct — PVA Virtual Cable Tester
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Assist in troubleshooting network configuration by listening for PVA
client/server UDP traffic (searches and beacons).

.. code-block:: text

   pvxvct [-C|-S] [-B hostip[:port]] [-H hostip]

   Options:
     -h               Print this message.
     -V               Print version and exit.
     -C               Show only client Searches.
     -S               Show only server Beacons.
     -B <host/ip>[:port]  Listen on the given interface(s).  May be repeated.
     -B <mcast>[,ttl#][@iface][:port]
     -H host          Show only messages from this peer.  May be repeated.
     -P pvname        Show only searches for this PV name.  May be repeated.

.. _pvxmshim:

|terminal| pvxmshim — Multicast shim
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Forward PVA multicast/broadcast UDP packets between network interfaces
or subnets.  Useful for bridging PVA across network segments where
broadcast does not naturally traverse.

.. code-block:: text

   pvxmshim [-L <ip>[@iface]]... [-F <ip>]

   Options:
     -L <ip>           Interface address to listen on.
     -L <ip>[@iface]   Join multicast group, optionally via a specific interface.
     -F <ip>           Forward received packets to destination address.

pvxs-cms tools
--------------

.. _pvxcert:

|terminal| pvxcert — Certificate Management
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

``pvxcert`` is a certificate management utility for querying certificate status and performing
administrative operations such as approving, denying, or revoking certificates managed by :ref:`pvacms`.

Usage
^^^^^

.. code-block:: text

 usage:
   pvxcert [options] <cert_id> Get certificate status
   pvxcert [file_options] [options] (-f | --file) <cert_file>
                                              Get certificate information from the specified cert file
   pvxcert [options] (-A | --approve) <cert_id>
                                              APPROVE pending certificate approval request (ADMIN ONLY)
   pvxcert [options] (-D | --deny) <cert_id>  DENY pending certificate approval request (ADMIN ONLY)
   pvxcert [options] (-R | --revoke) <cert_id>
                                              REVOKE certificate (ADMIN ONLY)
   pvxcert [options] (-l | --list)     List certificates
   pvxcert [options] --review-pending    Review certificates awaiting a decision
   pvxcert [options] --review-issued     Review issued certificates for revocation
   pvxcert (-h | --help)                      Show this help message and exit
   pvxcert (-V | --version)                   Print version and exit

 file_options:
   (-p | --password)                          Prompt for password

 options:
   (-w | --timeout) <timout_secs>             Operation timeout in seconds.  Default 5.0s
   (--cert-pv-prefix) <prefix>                Status PV prefix for the <cert_id> form.  Default CERT:STATUS:
   (--cert-list-pv-prefix) <prefix>           Prefix the listing is served under.  Default CERT
   (--format) <columns|csv|json>              How --list writes its table.  Default columns
   (--where) <expression>                     Narrow the listing.  See below
   (--pending)                                Short for --where "state:PENDING_APPROVAL"
   (--expiring) <period>                      Short for --where "expires_before:<period> and state:VALID"
   (--review-pending)                         Ask about each certificate awaiting a decision in turn.
                                              Answer approve, deny, skip, stop or cancel.  Nothing is
                                              written until you confirm once at the end
   (--review-issued)                          Ask about each issued certificate in turn, narrowed by
                                              --where.  Answer revoke, skip, stop or cancel
   (--all) [approve|deny]                     Decide every listed certificate without being asked.
                                              Takes approve or deny with --review-pending, no value
                                              with --review-issued
   (--yes)                                    Answer the final confirmation.  With --all this approves
                                              or revokes without checking any request identifier
   (-d | --debug)                             Debug mode: Shorthand for $PVXS_LOG="pvxs.*=DEBUG"
   (-v | --verbose)                           Verbose mode

Certificate ID Format
^^^^^^^^^^^^^^^^^^^^^

Certificates are identified by a compound ``<issuer>:<serial>`` string:

- ``<issuer>`` — first 8 hex digits of the issuer's Subject Key Identifier, lower case
- ``<serial>`` — certificate serial number, zero-padded to 20 digits

For example::

   27975e6b:07246297371190731775

This ID is displayed when certificates are created and in the certificate
details of PKCS#12 keychain files. ``pvxcert`` appends it to the status PV
prefix exactly as typed, so write it in this form.

Options
^^^^^^^

.. list-table::
   :widths: 35 65
   :header-rows: 1

   * - Option
     - Description
   * - ``<cert_id>``
     - Certificate identifier in ``<issuer>:<serial>`` format
   * - ``-f``, ``--file`` ``<cert_file>``
     - Read certificate information from a PKCS#12 keychain file, then query
       its status. Cannot be combined with ``-A``, ``-D`` or ``-R``.
   * - ``-p``, ``--password``
     - Prompt for keychain file password (use with ``-f``)
   * - ``-A``, ``--approve`` ``<cert_id>``
     - Approve a pending certificate request (**admin only**)
   * - ``-D``, ``--deny`` ``<cert_id>``
     - Deny a pending certificate request (**admin only**)
   * - ``-R``, ``--revoke`` ``<cert_id>``
     - Revoke a certificate in ``PENDING_APPROVAL``, ``PENDING`` or
       ``VALID``. An administrator may revoke any certificate but their own;
       anyone else may revoke a certificate whose common name matches the one
       they authenticated with.
   * - ``-l``, ``--list``
     - List the certificates the certificate manager holds, newest first.
       The request identifier column carries a value only for an
       administrator; it is present and empty for everyone else. Cannot be
       combined with ``-f``, ``-A``, ``-D``, ``-R`` or a certificate ID.
   * - ``--format`` ``<columns|csv|json>``
     - How ``--list`` writes its table. ``columns`` aligns it for reading,
       ``csv`` and ``json`` are for a spreadsheet or a program. The table
       goes to standard output and everything else to standard error, so it
       can be piped.
   * - ``--where`` ``<expression>``
     - Narrow what ``--list`` returns. A test is written ``field:value`` and tests
       join with ``and``, ``or`` and ``not``, grouped with brackets. Several
       values for one field are separated by ``|`` and mean any of them.
   * - ``--pending``
     - Short for ``--where "state:PENDING_APPROVAL"``. Cannot be combined with
       ``--where`` or ``--expiring``.
   * - ``--expiring`` ``<period>``
     - Short for ``--where "expires_before:<period> and state:VALID"``. Cannot be
       combined with ``--where`` or ``--pending``.
   * - ``--cert-pv-prefix`` ``<prefix>``
     - The status PV prefix the identifier is appended to (default
       ``CERT:STATUS:``). Ignored with ``-f``, which reads the full status PV
       name from the certificate.
   * - ``--cert-list-pv-prefix`` ``<prefix>``
     - The prefix the listing operation is served under (default ``CERT``)
   * - ``--review-pending``
     - Ask about each certificate awaiting a decision in turn
   * - ``--review-issued``
     - Ask about each issued certificate in turn, narrowed by ``--where``
   * - ``--all`` ``[approve|deny]``
     - Decide every listed certificate without being asked. Takes ``approve`` or ``deny``
       with ``--review-pending``, and no value with ``--review-issued``
   * - ``--yes``
     - Answer the final confirmation. Needs a terminal or ``--all``.
   * - ``-w``, ``--timeout`` ``<seconds>``
     - Operation timeout in seconds (default: 5.0)
   * - ``-d``, ``--debug``
     - Enable debug logging (sets ``PVXS_LOG="pvxs.*=DEBUG"``)
   * - ``-v``, ``--verbose``
     - Enable verbose output
   * - ``-h``, ``--help``
     - Show help message
   * - ``-V``, ``--version``
     - Print version information

The ``--where`` fields are ``id``, ``serial``, ``issuer``, ``name``, ``org``,
``unit``, ``country``, ``state``, ``type``, ``issued``, ``expires``,
``renew_by`` and ``changed``, and the ``_before`` and ``_after`` forms of the
date fields, such as ``expires_before``. The standard authenticator puts the
requester's host name in ``org``.

Examples
^^^^^^^^

**Check certificate status:**

.. code-block:: shell

   # Read a keychain file and query the status of its certificate
   pvxcert -f ~/.config/pva/1.5/client.p12

   # Query a password-protected keychain file
   pvxcert -p -f /path/to/server.p12

   # Query by certificate ID (issuer:serial)
   pvxcert 27975e6b:07246297371190731775

Example output of ``pvxcert -f``:

.. code-block:: text

   Certificate Details:
   ============================================

   Certificate ID : a63069fa:04178412689859943452
   Entity Subject : CN=admin, C=US
   Issuer Subject : CN=EPICS Root Certificate Authority, OU=EPICS Certificate Authority, O=certs.epics.org, C=US
   Valid From     : 2026-12-14 16:12:56 UTC
   Expires On     : 2027-06-14 16:12:56 UTC
   --------------------------------------------
   Primary Root CA         : CN=EPICS Root Certificate Authority, OU=EPICS Certificate Authority, O=certs.epics.org, C=US

   Certificate Status:
   ============================================
   Certificate ID: a63069fa:04178412689859943452
   Status        : VALID
   Status Issued : 2026-12-14 16:13:04 UTC
   Status Expires: 2026-12-14 16:43:04 UTC
   --------------------------------------------

A revoked certificate adds a ``Revocation Date:`` line. A keychain file that
cannot be read prints ``Not configured: <reason>`` under an
``Online Certificate Status:`` heading, and ``pvxcert`` exits ``0``.

The ``Root CA`` lines list the trust anchors the keychain holds, one per line,
the primary first, labelled ``Primary Root CA`` and ``Trusted Root CA``.
Nothing in the file marks which anchor is the primary one, so these lines are
where you see which it is, and catch the wrong one before anything is built on
the file. A keychain holding no anchors prints none of them.

A keychain may hold an anchor and no identity certificate at all. ``pvxcert`` then prints
``No identity certificate; trust anchors only:`` followed by the same listing.

The certificate lines and the status lines go to standard output, and the
headings and separators to standard error, so ``pvxcert -f <file> | ...``
carries the facts without the decoration.

**Administrative operations:**

.. code-block:: shell

   # Approve a pending certificate request (admin)
   pvxcert -A 27975e6b:07246297371190731775

   # Deny a pending certificate request (admin)
   pvxcert -D 27975e6b:07246297371190731775

   # Revoke a certificate
   pvxcert -R 27975e6b:07246297371190731775

A successful operation prints, for example:

.. code-block:: text

   Approve ==> CERT:STATUS:27975e6b:07246297371190731775 ==> Completed Successfully

.. note::

   Approving and denying require ``WRITE`` access at level 1 in the
   :ref:`pvacms` access security file. Revoking is also allowed to the holder
   of the certificate, identified by its common name, but not to an
   administrator for their own certificate.

``pvxcert`` sends a ``PUT`` to :ref:`pvacms` on the status PV of the
certificate:

.. code-block:: console

    Structure
        string     state    # APPROVED, DENIED, REVOKED

Reviewing several certificates at a time
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

``-A``, ``-D`` and ``-R`` each act on one certificate identifier you already know. To work
through a set, ``--review-pending`` and ``--review-issued`` list the certificates and ask about
each one in turn.

``--review-pending`` shows every certificate waiting for a decision. ``--review-issued`` shows
issued certificates, narrowed by the same ``--where`` filter the listing mode uses, and is for
revoking them.

Answer each question with ``approve``, ``deny`` or ``revoke`` as the mode allows, or:

.. list-table::
   :widths: 20 80
   :header-rows: 1

   * - Answer
     - Meaning
   * - ``skip``
     - Leave this certificate alone and move to the next
   * - ``stop``
     - Leave this certificate and all the remaining ones alone, and go to the final review
   * - ``cancel``
     - Abandon the run, including the decisions already made, without changing anything

``s`` is not accepted, because it could mean either ``skip`` or ``stop``. ``a``, ``d``, ``r``
and ``c`` are accepted.

Nothing is written until a single confirmation at the end, which defaults to no. Just before it,
the status of every decided certificate is read again, and any that has changed since the
listing is dropped and reported rather than written over.

Certificates the certificate manager will not accept a revocation for are listed with the reason
and never asked about: those with a status other than ``PENDING_APPROVAL``, ``PENDING`` or
``VALID``. An administrator's own certificate is offered like any other, and the certificate
manager's refusal is reported against it.

.. code-block:: shell

   # Work through the certificates waiting for a decision
   pvxcert --review-pending

   # Work through the certificates issued to one host
   pvxcert --review-issued --where "org:cage.epics.org and state:VALID"

The request identifier is shown for each certificate waiting for a decision, in the same form
:ref:`authnstd_tool` gave the person who asked for it. The certificate creation request travels
in clear text, so compare the identifier on screen against the one the requester sent you before
approving.

.. warning::

   ``--all`` decides every listed certificate without asking, and with ``--yes`` it also answers
   the final confirmation. Together they approve or revoke the whole list without showing you a
   single certificate, and without any opportunity to check a request identifier. Revocation
   cannot be undone.

With no terminal to read answers from and no ``--all``, the listing is printed, nothing is
written, and the exit code is 3.

What ``pvxcert`` exits with
^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. list-table::
   :widths: 10 90
   :header-rows: 1

   * - Code
     - Meaning
   * - ``0``
     - Did what was asked. A query that matched nothing is also ``0``.
   * - ``1``
     - Failed.
   * - ``2``
     - Interrupted before it finished.
   * - ``3``
     - The command line was wrong.
   * - ``4``
     - Timed out.
   * - ``5``
     - Some operations in a batch failed while others succeeded.


Asking for status from outside the laboratory
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

A status query reads public information, so it normally runs over plain TCP.
That fails where the only route out is a TLS name server. When at least one
name server in ``EPICS_PVA_NAME_SERVERS`` begins ``pvas://`` and a keychain is
configured, ``pvxcert`` keeps TLS and stops checking its own certificate's
status instead, which is the check it could not complete anyway. With no TLS
route or no keychain it turns TLS off.

One ``pvas://`` entry is enough; the rest of the list may be plain. The prefix
is matched literally, so it must be lower case.

This applies to the default query only. ``--approve``, ``--deny`` and
``--revoke`` keep whatever the configuration gives them.

How an authority identifier is written
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

The authenticators' ``-i``/``--issuer`` option and the ``EPICS_PVA_AUTH_ISSUER``
and ``EPICS_PVAS_AUTH_ISSUER`` variables take an authority identifier as
hexadecimal digits, with colons, hyphens, spaces and tabs ignored and capitals
folded, so all of these name the same authority:

.. code-block:: text

   807feda5
   807feda5e03690086b8d04be73a7ca68495afaee
   807FEDA5E03690086B8D04BE73A7CA68495AFAEE
   80:7F:ED:A5:E0:36:90:08:6B:8D:04:BE:73:A7:CA:68:49:5A:FA:EE

Nothing is shortened on the way in. What you write is what is compared, and
comparison runs over the digits you gave, so giving more of the identifier is a
stronger statement about which authority you mean. A PV name always carries the
first 8 digits, so the short and the whole form address the same service.

At least 8 digits are required. Fewer is refused with ``'<text>' is too short to
name a certificate authority: at least 8 hexadecimal digits are needed``, and
anything that is not a hexadecimal digit or one of the ignored separators is
refused with ``'<text>' is not an issuer identifier: it is written as
hexadecimal digits, optionally separated by colons``.

Eight digits is 32 bits. That is enough to say which certificate manager to ask
and not enough to decide which authority to trust, so establishing trust for the
first time needs the identifier in full. See :doc:`/protocol-spec/spva` §9.1.

.. _authnstd_tool:

|terminal| authnstd — Standard Authenticator
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Obtain a client, server, or IOC certificate using self-declared credentials
(username and hostname).  Certificates start in ``PENDING_APPROVAL`` unless
the site policy bypasses approval for this usage type.

A keychain that holds no certificate authority must name one with ``--issuer``
or ``EPICS_PVA_AUTH_ISSUER``, giving the ``Issuer SKID`` from the PVACMS banner
in full. Otherwise every authenticator refuses before sending anything:

.. code-block:: text

   ERR cms.auth.common No trusted issuer available: specify the expected issuer with --issuer (or EPICS_PVA_AUTH_ISSUER), or pre-provision a keychain containing the certificate authority to trust (authnstd --trust-anchor --issuer <id>). This prevents silently trusting an authority delivered over an untrusted channel.

See the authnstd section in :doc:`/programmers-ref/spva-authentication`
for full details, including prior-approval inheritance behaviour.

.. code-block:: shell

   export EPICS_PVA_AUTH_ISSUER=a63069fad41ee40ae04a54554d952755ba38997b

   # Create a client certificate for the current user
   authnstd

   # Create a server certificate for IOC1 at KLYS LI01
   authnstd -u server -n IOC1 -o "KLYS:LI01:10" --ou "FACET"

   # Name a unit inside another unit: innermost first, so staff is inside beamline
   authnstd -u client -n visitor -o lbnl --ou staff --ou beamline

   # Download the Trust Anchor only (no entity certificate); --issuer is required
   authnstd --trust-anchor --issuer a63069fad41ee40ae04a54554d952755ba38997b

   # Replace a certificate the keychain already holds
   authnstd --force

A request that waits for approval prints the request identifier to send to the
administrator:

.. code-block:: text

   email this Certificate Request ID: SEJY-GWCM-57PB-EPN7, to your SPVA administrator for approval
   Keychain file created   : /home/alice/.config/pva/1.5/client.p12
   Certificate identifier  : a63069fa:10725356834836835769
   Primary Root CA         : CN=EPICS Root Certificate Authority, OU=EPICS Certificate Authority, O=certs.epics.org, C=US

.. note::

   ``--ou`` may be given more than once and the order says which unit encloses which, read
   **innermost first**.  The example above produces the subject
   ``CN=visitor,OU=staff,OU=beamline,O=lbnl,C=US``: the holder is in staff, staff is in
   beamline.  Through the environment the values share
   ``EPICS_PVA_AUTH_ORGANIZATIONAL_UNIT`` and are separated by ``;``, in the same order.

   Getting the order backwards produces a certificate asserting the opposite containment, which
   is accepted, so it is worth checking.  Belonging to two sibling units is two certificates,
   not one certificate naming both.  See :ref:`naming a unit inside another unit <nested_organizational_units>`.

.. _authnkrb_tool:

|terminal| authnkrb — Kerberos Authenticator
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Obtain a certificate using an existing Kerberos ticket.  Run ``kinit``
first to obtain a ticket, then run ``authnkrb``.

See the authnkrb section in :doc:`/programmers-ref/spva-authentication`
for full details.

.. code-block:: shell

   kinit -l 24h greg@SLAC.STANFORD.EDU
   authnkrb --issuer a63069fad41ee40ae04a54554d952755ba38997b

   # Specify a non-default Kerberos realm
   authnkrb --krb-realm EPICS.ORG

   # Create a server certificate
   authnkrb -u server

.. _authnldap_tool:

|terminal| authnldap — LDAP Authenticator
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Obtain a certificate by authenticating against an LDAP directory service.

See the authnldap section in :doc:`/programmers-ref/spva-authentication`
for full details.

.. code-block:: shell

   # Prompt for LDAP password
   authnldap --issuer a63069fad41ee40ae04a54554d952755ba38997b

   # Supply password on command line (for scripting)
   authnldap -p secret

   # Point to a specific LDAP server
   authnldap --ldap-host ldap.site.example.com --ldap-port 389

.. _pvxperf:

|terminal| pvxperf — GET Latency and Throughput Benchmark
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

``pvxperf`` is a self-contained benchmark that measures GET round-trip latency and throughput
across five protocol modes. It quantifies the performance cost of TLS and certificate monitoring
relative to plain PVA, running all traffic over loopback for repeatable results on the same hardware.

Protocol Modes
^^^^^^^^^^^^^^

.. list-table::
   :widths: 18 22 22 22 8 8
   :header-rows: 1

   * - Mode
     - Client
     - Server
     - PV Name
     - TLS
     - Cert Monitoring
   * - ``CA``
     - ``ca_array_get()`` / ``ca_array_get_callback()``
     - ``softIoc`` child process
     - ``PVXPERF:CA:BENCH``
     - N/A
     - N/A
   * - ``EPICS_PVA``
     - pvAccessCPP ``ChannelGet::get()``
     - ``softIocPVA`` child process
     - ``PVXPERF:CA:BENCH``
     - No
     - No
   * - ``PVXS_PVA``
     - pvxs ``reExecGet()`` expert API
     - In-process ``BenchmarkSource`` (default) or ``softIocPVX`` child (``--pvxs-server external``)
     - ``PVXPERF:PVXS_PVA:BENCH`` (in-process) / ``PVXPERF:PVXS:BENCH`` (external)
     - No
     - No
   * - ``SPVA``
     - pvxs ``reExecGet()`` over TLS
     - In-process ``BenchmarkSource`` (default) or ``softIocPVX`` child (``--pvxs-server external``)
     - ``PVXPERF:SPVA:BENCH`` (in-process) / ``PVXPERF:PVXS:BENCH`` (external)
     - Yes
     - ``disableStatusCheck(true)``
   * - ``SPVA_CERTMON``
     - pvxs ``reExecGet()`` over TLS
     - In-process ``BenchmarkSource`` (default) or ``softIocPVX`` child (``--pvxs-server external``)
     - ``PVXPERF:SPVA_CERTMON:BENCH`` (in-process) / ``PVXPERF:PVXS:BENCH`` (external)
     - Yes
     - Real PVACMS

Server Implementations
^^^^^^^^^^^^^^^^^^^^^^

**CA and EPICS_PVA** use external ``softIoc`` / ``softIocPVA`` child processes (fork/exec) serving
a waveform record. This ensures real TCP loopback communication, not in-process shortcuts. The IOC
executables are located via compile-time paths (``PVXPERF_EPICS_BASE`` and ``PVXPERF_PVXS``).

**PVXS_PVA, SPVA, and SPVA_CERTMON** default to an in-process ``BenchmarkSource``, a custom
:doc:`pvxs::server::Source </maintainer-docs/api-reference-pvxs-server-source>` subclass that stamps each GET response with a ``benchCounter`` (monotonically
incrementing ``UInt64``) and ``benchTimestampNs`` (``Int64``, steady_clock nanoseconds). Unlike
:doc:`pvxs::server::SharedPV </maintainer-docs/api-reference-pvxs-server-sharedpv>`
which clones a cached value, ``BenchmarkSource`` creates a fresh
response for every GET. Use ``--pvxs-server external`` to switch to a ``softIocPVX`` child process
(pvxs-based IOC, supports TLS) for an apples-to-apples comparison with CA/EPICS_PVA.

Payload Structure
^^^^^^^^^^^^^^^^^

The response type extends ``NTScalar{Float64A}`` with two additional fields:

.. code-block:: text

   value            : Float64A  (array of doubles, size = --sizes parameter)
   benchCounter     : UInt64    (increments per GET, server-side)
   benchTimestampNs : Int64     (steady_clock nanoseconds at server reply time)

Usage
^^^^^

.. code-block:: text

   pvxperf [options]           Run benchmarks
   pvxperf -h                  Show help
   pvxperf -V                  Print version

CLI Options
^^^^^^^^^^^

.. list-table::
   :widths: 35 50 15
   :header-rows: 1

   * - Option
     - Description
     - Default
   * - ``--modes`` ``<list>``
     - Comma-separated protocol modes: ``ca,epics_pva,pvxs_pva,spva,spva_certmon``
     - all five
   * - ``--sizes`` ``<list>``
     - Comma-separated array sizes in doubles
     - ``1,10,100,1000,10000,100000``
   * - ``--parallelism`` ``<list>``
     - Comma-separated parallelism values
     - ``1,10,100,1000``
   * - ``--samples`` ``<N>``
     - Number of measured GETs per data point
     - ``1000``
   * - ``--warmup`` ``<N>``
     - Number of warmup GETs to discard
     - ``100``
   * - ``--output`` ``<file>``
     - CSV output file
     - stdout
   * - ``--pvxs-server`` ``<mode>``
     - PVXS server: ``in-process`` (BenchmarkSource) or ``external`` (softIocPVX child)
     - ``in-process``
   * - ``--keychain`` ``<path>``
     - TLS keychain file for SPVA modes
     -
   * - ``--setup-cms``
     - Auto-bootstrap PVACMS with temp certs (see ``CMS Bootstrap`` section below)
     -
   * - ``--external-cms``
     - Use an already-running PVACMS instance
     -
   * - ``--cms-db`` ``<path>``
     - Path to existing PVACMS SQLite database
     -
   * - ``--cms-keychain`` ``<path>``
     - Path to existing PVACMS server keychain
     -
   * - ``--cms-acf`` ``<path>``
     - Path to existing PVACMS ACF file
     -
   * - ``--benchmark-phases``
     - Run connection phase timing after the GET benchmark
     -
   * - ``--phase-iterations`` ``<N>``
     - Connect/disconnect cycles for phase timing
     - ``50``
   * - ``--phase-output`` ``<file>``
     - Separate CSV file for phase timing results
     -
   * - ``-d``, ``--debug``
     - Enable PVXS debug logging
     -
   * - ``-V``, ``--version``
     - Print version and exit
     -
   * - ``-v``, ``--verbose``
     - Verbose mode
     -

Example: Full Benchmark with Phase Timing
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: shell

   pvxperf --setup-cms \
       --modes ca,epics_pva,pvxs_pva,spva,spva_certmon \
       --sizes 1,10,100,1000,10000,100000 \
       --parallelism 1,10,100,1000 \
       --samples 1000 --warmup 100 \
       --output results/pvxperf_get_results.csv \
       --benchmark-phases --phase-iterations 50 \
       --phase-output results/pvxperf_phases.csv

CSV Output Schemas
^^^^^^^^^^^^^^^^^^

**GET Throughput CSV** — one row per sample per data point:

.. code-block:: text

   protocol,array_size,parallelism,iteration,gets_per_second,per_getter_gets_per_second,total_gets,duration_seconds

.. list-table::
   :widths: 35 65
   :header-rows: 1

   * - Column
     - Description
   * - ``protocol``
     - ``CA``, ``EPICS_PVA``, ``PVXS_PVA``, ``SPVA``, or ``SPVA_CERTMON``
   * - ``array_size``
     - Number of doubles in the response array
   * - ``parallelism``
     - Number of parallel GET operations
   * - ``iteration``
     - Sample number (1..N where N = ``--samples``)
   * - ``gets_per_second``
     - Aggregate throughput: ``parallelism × 1e6 / per_get_us``
   * - ``per_getter_gets_per_second``
     - Per-getter throughput: ``1e6 / per_get_us``
   * - ``total_gets``
     - Number of GETs in this batch (= parallelism)
   * - ``duration_seconds``
     - Wall-clock time for this batch

**Phase Timing CSV** — one row per phase per iteration:

.. code-block:: text

   test_type,protocol,iteration,phase,duration_us

.. list-table::
   :widths: 25 75
   :header-rows: 1

   * - Column
     - Description
   * - ``test_type``
     - Always ``connection_phase``
   * - ``protocol``
     - ``PVXS_PVA``, ``SPVA``, or ``SPVA_CERTMON``
   * - ``iteration``
     - Cycle number (1..N where N = ``--phase-iterations``)
   * - ``phase``
     - ``search``, ``tcp_connect``, ``validation``, ``create_channel``, or ``total``
   * - ``duration_us``
     - Duration in microseconds

.. _benchmark_methodology:

Measurement Methodology
^^^^^^^^^^^^^^^^^^^^^^^

``pvxperf`` measures wall-clock time of individual GET operations (or batches of parallel GETs).

**GET Benchmark**

Each data point (mode × array_size × parallelism) consists of:

1. **Connection setup** — client connects to server, performs PVA INIT handshake once per Operation
2. **Warmup phase** — N GETs discarded to stabilise connections, caches, and JIT paths
3. **Measurement phase** — N timed GET samples
4. **Statistics** — median, mean, P25/P75/P99, min/max, coefficient of variation (CV%), and
   throughput (gets/sec derived from median latency)

The pvxs ``reExecGet()`` API (enabled via ``PVXS_ENABLE_EXPERT_API``) performs the PVA INIT
handshake once per Operation, then each subsequent ``reExecGet()`` call sends only the EXEC
message, achieving true single-round-trip GETs comparable to CA's ``ca_array_get()``.

For parallel GETs (parallelism > 1), all N Operations are created with ``autoExec(false)``,
initialised in parallel, then for each sample all N ``reExecGet()`` calls are issued
simultaneously. The batch completion time is measured and per-GET latency is ``batch_time / N``.

**Connection Phase Timing**

Measures per-phase connection setup overhead by parsing pvxs debug log messages captured via
``errlogAddListener()``. Only ``PVXS_PVA``, ``SPVA``, and ``SPVA_CERTMON`` are measured; CA and
EPICS_PVA are excluded.

Two pvxs loggers are set to DEBUG during phase timing:

- ``pvxs.st.cli`` — state transition messages (Connecting, Connected, Validated, Active)
- ``pvxs.cli.io`` — protocol message arrivals (search responses)

.. list-table::
   :widths: 22 39 39
   :header-rows: 1

   * - Phase
     - Start Event
     - End Event
   * - ``search``
     - First ``Search tick`` message
     - ``Connecting`` state transition
   * - ``tcp_connect``
     - ``Connecting``
     - ``Connected`` (includes TLS handshake for SPVA modes)
   * - ``validation``
     - ``Connected``
     - ``Validated`` (PVA auth negotiation)
   * - ``create_channel``
     - ``Validated``
     - ``Active`` (for SPVA_CERTMON, gated on cert status)
   * - ``total``
     - End-to-end from first search
     - Channel active

Each iteration is a full connect, GET, disconnect cycle with a fresh client and server.

.. note::

   For ``SPVA_CERTMON``, inner cert-status clients also produce log messages. These are filtered
   by PV name (only ``PVXPERF:`` messages for channel transitions) and by port-based whitelist
   (only the benchmark server's known TCP/TLS ports for connection transitions).

.. _cms_bootstrap:

CMS Bootstrap (``--setup-cms``)
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

The ``--setup-cms`` option bootstraps the entire PVACMS and certificate infrastructure from
scratch, creating a fully isolated temporary environment that won't interfere with any existing
PVACMS installation:

1. Creates a temp directory (``mkdtemp("pvxperf-cms-XXXXXX")``) for all CMS state
2. Launches ``pvacms`` as a child process with all state isolated:

   .. code-block:: shell

      pvacms --certs-dont-require-approval \
        -c <tmpdir>/cert_auth.p12 -d <tmpdir>/certs.db \
        -p <tmpdir>/pvacms.p12 --acf <tmpdir>/pvacms.acf \
        -a <tmpdir>/admin.p12

3. Waits for PVACMS readiness (probes ``CERT:ROOT:*`` PV)
4. Provisions server keychain via ``authnstd -n pvxperf-server -u server``
5. Provisions client keychain via ``authnstd -n pvxperf-client -u client``
6. Runs benchmarks using the provisioned keychains
7. On cleanup: sends SIGTERM to PVACMS and removes the temp directory

PVACMS runs on fixed non-default ports (UDP 15076, TCP 15075, TLS 15076) to avoid collision with
production services. All benchmark traffic stays on loopback.

Use ``--external-cms`` to point at an already-running PVACMS, or supply explicit paths with
``--cms-db``, ``--cms-keychain``, and ``--cms-acf``.

Network Architecture
^^^^^^^^^^^^^^^^^^^^

**Loopback Server Configuration**

``PVXS_PVA``, ``SPVA``, and ``SPVA_CERTMON`` servers use ``loopbackServerConfig()``, which binds
to ``127.0.0.1`` on ephemeral ports with ``auto_beacon=false``. This is intentionally not
``Config::isolated()`` — the pvxs ``isolated()`` method disables certificate status checking,
which would defeat the ``SPVA_CERTMON`` benchmark.

**SPVA_CERTMON Inner Client Discovery**

When pvxs creates a TLS server or client with ``disableStatusCheck(false)``, it internally
creates a plain-PVA inner client for cert status monitoring. The inner client config is derived
from the outer config.

``loopbackServerConfig(kPvacmsUdpPort=15076)`` injects ``127.0.0.1:15076`` into
``beaconDestinations``, which propagates to the inner client's ``addressList``, allowing it to
discover PVACMS.

.. list-table::
   :widths: 40 20 20 20
   :header-rows: 1

   * - Component
     - UDP
     - TCP
     - TLS
   * - PVACMS child
     - 15076
     - 15075
     - 15076
   * - Benchmark server
     - ephemeral
     - ephemeral
     - ephemeral

.. _benchmark_results:

Benchmark Results
^^^^^^^^^^^^^^^^^

The following results were collected on Apple Silicon using the command:

.. code-block:: shell

   pvxperf --setup-cms \
       --modes ca,epics_pva,pvxs_pva,spva,spva_certmon \
       --sizes 1,10,100,1000,10000,100000 \
       --parallelism 1,10,100,1000 \
       --samples 1000 --warmup 100 \
       --output /tmp/pvxperf_results.csv \
       --benchmark-phases --phase-iterations 50 \
       --phase-output /tmp/pvxperf_phases.csv

**Environment**

.. list-table::
   :widths: 30 70

   * - Platform
     - macOS darwin-aarch64 (Apple Silicon)
   * - EPICS Base
     - R7.0.10
   * - PVXS
     - 1.4.1
   * - OpenSSL
     - 3.6.1
   * - Transport
     - loopback (127.0.0.1), isolated server and client in the same process

**Benchmark Configuration:** up to 1000 parallel GETs, 1000 samples per data point, 100 warm-up GETs.

.. figure:: pvxperf_results.png
   :alt: pvxperf benchmark results — sequential and parallel GET throughput across protocol modes
   :width: 100%

   Comparative GET throughput across all five protocol modes at varying payload sizes.
   Left chart: sequential (single GET) performance. Right chart: parallel (1000 concurrent GETs) performance.

**Sequential Mode (1 sequential GET) — GETs/s**

.. list-table::
   :widths: 20 20 20 20 20
   :header-rows: 1

   * - Payload
     - CA
     - PVA
     - SPVA
     - SPVA_CERTMON
   * - 1 Double
     - 33,264
     - 13,792
     - 12,435
     - 11,457
   * - 10 Doubles
     - 28,135
     - 14,861
     - 11,549
     - 12,848
   * - 100 Doubles
     - 30,757
     - 14,866
     - 12,984
     - 13,221
   * - 1K Doubles
     - 13,951
     - 15,821
     - 14,053
     - 12,588
   * - 10K Doubles
     - 18,546
     - 12,510
     - 12,410
     - 11,818
   * - 100K Doubles
     - 4,192
     - 16,659
     - 13,174
     - 12,853

In sequential mode all protocols perform in the same order of magnitude (roughly 10,000–30,000
GETs/s). CA leads at small payloads due to its lightweight wire format, but drops sharply at 100K
doubles. SPVA and SPVA_CERTMON are within 5–15% of plain PVA, demonstrating that the TLS overhead
and certificate status monitoring add minimal cost to sequential operations.

**Parallel Mode (1000 parallel GETs) — GETs/getter/s**

.. list-table::
   :widths: 20 20 20 20 20
   :header-rows: 1

   * - Payload
     - CA
     - PVA
     - SPVA
     - SPVA_CERTMON
   * - 1 Double
     - 3,074
     - 130,196
     - 78,663
     - 77,822
   * - 10 Doubles
     - 3,804
     - 130,564
     - 79,685
     - 80,688
   * - 100 Doubles
     - 2,654
     - 130,294
     - 80,576
     - 81,070
   * - 1K Doubles
     - 789
     - 127,366
     - 79,466
     - 79,176
   * - 10K Doubles
     - 105
     - 130,895
     - 78,096
     - 79,973
   * - 100K Doubles
     - 52
     - 130,373
     - 79,157
     - 80,675

Under high parallelism the picture changes dramatically. PVA throughput reaches ~130K GETs/getter/s
and remains flat across payload sizes. SPVA and SPVA_CERTMON sustain ~79K GETs/getter/s — about
60% of plain PVA — with the TLS overhead being the primary differentiator. Certificate status
monitoring (SPVA_CERTMON) adds negligible additional cost compared to SPVA alone. CA throughput
collapses to double-digit GETs/getter/s at large payloads because each ``ca_array_get()`` involves
a full TCP round-trip per getter, whereas the pvxs ``reExecGet()`` API multiplexes all operations
over shared connections.

**Test Methodology**

Each data point measures wall-clock time of individual GET operations (or batches of parallel GETs):

- **Warmup Phase** — 100 GETs discarded to establish connections, fill caches, and stabilise JIT paths
- **Measurement Phase** — 1000 timed GET samples; measures from when sent to when received
- **Statistics** — median, mean, P25/P75/P99, min/max, coefficient of variation (CV%),
  throughput (gets/sec derived from median latency)

Build-Time IOC Paths
^^^^^^^^^^^^^^^^^^^^

The external IOC executables (used by CA, EPICS_PVA, and ``--pvxs-server external`` modes) are
located via paths compiled into the binary at build time.  These are set in the ``Makefile`` from
EPICS build system variables, which must be defined in ``configure/RELEASE.local``:

.. list-table::
   :widths: 45 20 15
   :header-rows: 1

   * - Makefile Variable
     - IOC Binary
     - Used By
   * - ``$(EPICS_BASE)/bin/$(EPICS_HOST_ARCH)/softIoc``
     - ``softIoc``
     - CA
   * - ``$(EPICS_BASE)/bin/$(EPICS_HOST_ARCH)/softIocPVA``
     - ``softIocPVA``
     - EPICS_PVA
   * - ``$(PVXS)/bin/$(EPICS_HOST_ARCH)/softIocPVX``
     - ``softIocPVX``
     - PVXS_PVA, SPVA, SPVA_CERTMON (external mode)

Run ``pvxperf --help`` to see the actual compiled-in paths.

Out of Scope
^^^^^^^^^^^^

- Network-level benchmarking (application-layer only)
- Automated chart generation (CSV feeds external tools like Excel)
- Distributed/multi-host testing
- Gateway topology benchmarking
