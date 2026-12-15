.. _cli_tools:

|cli| Command line tools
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

|terminal| pvxget: Get a PV value
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Perform a one-shot GET on one or more PVs and print the result.

.. code-block:: text

   pvxget [options] [pvname ...]

   Options:
     -h        Show this message.
     -V        Print version and exit.
     -r <req>  pvRequest condition, for example "field(value)".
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

|terminal| pvxput: Put a value to a PV
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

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

|terminal| pvxmonitor: Monitor a PV
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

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

Only builds with TLS support have the ``-w`` option.

Examples:

.. code-block:: shell

   # Monitor a PV
   pvxmonitor MY:PV

   # Monitor in tree format
   pvxmonitor -F tree MY:PV

.. _pvxinfo:

|terminal| pvxinfo: Introspect PV type
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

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

|terminal| pvxcall: RPC call
~~~~~~~~~~~~~~~~~~~~~~~~~~~~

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

|terminal| pvxlist: Discover servers and PVs
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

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
               '0' disables timeout, useful with -v.

Examples:

.. code-block:: shell

   # Monitor beacons to detect servers coming online/offline
   pvxlist -w 0 -v

   # List all PV names (warning: high network load)
   pvxlist $(pvxlist -w 5)

.. _pvxvct:

|terminal| pvxvct: PVA virtual cable tester
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Assist in troubleshooting network configuration by listening for PVA
client/server UDP traffic (searches and beacons).

.. code-block:: text

   pvxvct [-C|-S] [-B hostip[:port]] [-H hostip]

   Options:
     -h               Print this message.
     -V               Print version and exit.
     -v               Print debug messages.
     -C               Show only client Searches.
     -S               Show only server Beacons.
     -B <host/ip>[:port]  Listen on the given interface(s).  May be repeated.
     -B <mcast>[,ttl#][@iface][:port]
     -H host          Show only messages from this peer.  May be repeated.
     -P pvname        Show only searches for this PV name.  May be repeated.

Without ``-B``, ``pvxvct`` listens on port 5076 of every Internet Protocol version 4 (IPv4)
address, and ``-B`` defaults to port 5076. ``-H`` takes a host name or IP address, optionally followed by a network mask such as
``/24`` or ``/255.255.255.0``.

.. _pvxmshim:

|terminal| pvxmshim: Multicast shim
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

A compatibility shim for PVA clients and servers that do not use IPv4 multicast. ``pvxmshim``
listens for PVA searches and beacons on the ``-L`` addresses and forwards them to the ``-F``
addresses.

.. code-block:: text

   pvxmshim [-L <ip>[@iface]]... [-F <ip>]...

   Options:
     -L <ip>                 Interface address to listen on.
     -L <ip>[@iface]         Join multicast group, optionally via a specific interface.
     -F <ip>                 Forward received packets to destination unicast/broadcast address.
     -F <ip>[,ttl#][@iface]  Forward received packets to destination multicast group,
                             optionally with a TTL and outbound interface.
     -h                      Show this message.
     -V                      Show versions.

Addresses must be IPv4. An address without a port uses ``EPICS_PVAS_BROADCAST_PORT``, or
``EPICS_PVA_BROADCAST_PORT``, or 5076.

The following command forwards searches from clients on the local host to a multicast group:

.. code-block:: shell

   pvxmshim -L 127.0.0.1:15076 -F 224.1.1.1,255

pvxs-cms tools
--------------

.. _pvxcert:

|terminal| pvxcert: Certificate management
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

``pvxcert`` is a certificate management utility for querying certificate status, listing
certificates, and approving, denying, or revoking certificates managed by :ref:`pvacms`.

Usage
^^^^^

``pvxcert --help`` prints a description, the following summary, the filter syntax, and the exit
codes:

.. code-block:: text

 usage:
   pvxcert [options] <cert_id> Get certificate status
   pvxcert [file_options] [options] (-f | --file) <cert_file>
                                              Get certificate information from the specified cert file
   pvxcert [options] (-A | --approve) <cert_id>
                                              APPROVE pending certificate approval request (ADMIN ONLY)
   pvxcert [options] (-D | --deny) <cert_id>  DENY pending certificate approval request (ADMIN ONLY)
   pvxcert [options] (-R | --revoke) <cert_id>
                                              REVOKE certificate (ADMIN, or the certificate's own holder)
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
   (-d | --debug)                             Debug mode: Shorthand for $PVXS_LOG="pvxs.*=DEBUG,cms.*=DEBUG"
   (-v | --verbose)                           Verbose mode

Certificate ID format
^^^^^^^^^^^^^^^^^^^^^

Certificates are identified by a compound ``<issuer>:<serial>`` string:

- ``<issuer>``: the first 8 hexadecimal digits of the issuer's subject key identifier (SKID), in
  lower case
- ``<serial>``: the certificate serial number in decimal, padded with zeros to 20 digits

For example::

   27975e6b:07246297371190731775

``pvxcert -f`` and ``pvxcert --list`` show the ID in this form. The
``Certificate identifier`` line that the authenticators print leaves out the
leading zeros of the serial number. ``pvxcert`` appends the ID to the status PV
prefix exactly as typed, so write it in this form.

Options
^^^^^^^

.. list-table::
   :widths: 35 65
   :header-rows: 1

   * - Option
     - Description
   * - ``<cert_id>``
     - Certificate identifier in ``<issuer>:<serial>`` format. On its own, ``pvxcert``
       prints the certificate's status.
   * - ``-f``, ``--file`` ``<cert_file>``
     - Read certificate information from a PKCS#12 keychain file, then query
       its status. Cannot be combined with ``-A``, ``-D`` or ``-R``.
   * - ``-p``, ``--password``
     - Prompt for the keychain file password. Only with ``-f``.
   * - ``-A``, ``--approve`` ``<cert_id>``
     - Approve a certificate in ``PENDING_APPROVAL``. It becomes ``VALID``, or
       ``PENDING``, ``PENDING_RENEWAL`` or ``EXPIRED`` as its dates require.
       Administrators only.
   * - ``-D``, ``--deny`` ``<cert_id>``
     - Deny a certificate in ``PENDING_APPROVAL``. It becomes ``REVOKED``.
       Administrators only.
   * - ``-R``, ``--revoke`` ``<cert_id>``
     - Revoke a certificate in ``PENDING_APPROVAL``, ``PENDING``, ``VALID``
       or ``PENDING_RENEWAL``. An administrator may revoke any certificate but their own;
       anyone else may revoke a certificate whose common name matches the one
       they authenticated with.
   * - ``-l``, ``--list``
     - List the certificates the certificate manager holds, newest first, with
       the trust anchor last. The request identifier column carries a value only
       for an administrator; it is present and empty for everyone else. Cannot be
       combined with ``-f``, ``-A``, ``-D``, ``-R`` or a certificate ID.
   * - ``--format`` ``<columns|csv|json>``
     - How ``--list`` writes its table. ``columns`` (the default) aligns it for
       reading. ``csv`` writes the column headings, then one line for each
       certificate. ``json`` writes an array of objects keyed by the field names
       ``cert_id``, ``type``, ``subject``, ``status``, ``expires``, ``issued``,
       ``status_changed``, ``renew_by`` and ``request_id``. The table goes to
       standard output and everything else to standard error, so it can be
       piped. Only with ``--list``.
   * - ``--where`` ``<expression>``
     - Narrow the certificates ``--list`` returns or ``--review-issued`` asks about,
       with a :ref:`filter expression <pvxcert_filter>`. Only with ``--list`` or
       ``--review-issued``.
   * - ``--pending``
     - Short for ``--where "state:PENDING_APPROVAL"``. Only with ``--list`` or
       ``--review-issued``, and not with ``--where`` or ``--expiring``.
   * - ``--expiring`` ``<period>``
     - Short for ``--where "expires_before:<period> and state:VALID"``, as in
       ``--expiring 30d``. Only with ``--list`` or ``--review-issued``, and not
       with ``--where`` or ``--pending``.
   * - ``--cert-pv-prefix`` ``<prefix>``
     - The status PV prefix the identifier is appended to (default
       ``CERT:STATUS:``). Ignored with ``-f``, which reads the full status PV
       name from the certificate.
   * - ``--cert-list-pv-prefix`` ``<prefix>``
     - The prefix the listing operation is served under (default ``CERT``).
       ``pvxcert`` calls ``<prefix>:LIST``.
   * - ``--review-pending``
     - Ask about each certificate awaiting a decision in turn. Not with
       ``--where``, ``--pending`` or ``--expiring``.
   * - ``--review-issued``
     - Ask about each issued certificate in turn, narrowed by ``--where``
   * - ``--all`` ``[approve|deny]``
     - Decide every listed certificate without being asked. Takes ``approve`` or ``deny``
       with ``--review-pending``, and no value with ``--review-issued``
   * - ``--yes``
     - Answer the final confirmation. Only with ``--review-pending`` or
       ``--review-issued``, and needs a terminal or ``--all``.
   * - ``-w``, ``--timeout`` ``<seconds>``
     - Operation timeout in seconds (default: 5)
   * - ``-d``, ``--debug``
     - Log the ``pvxs.*`` and ``cms.*`` categories at debug level.
   * - ``-v``, ``--verbose``
     - Print the effective client configuration, or with ``--list`` the PV it
       calls
   * - ``-h``, ``--help``
     - Show help message
   * - ``-V``, ``--version``
     - Print version information. Cannot be combined with other options.

The two review modes cannot be combined with each other, or with ``-l``,
``-f``, ``-A``, ``-D``, ``-R`` or a certificate ID. ``pvxcert`` refuses a
combination the table rules out and exits ``3``:

.. code-block:: text

   2026-12-14T18:05:33.591518000 ERR cms.certs.tool Error: --where, --pending and --expiring only apply to --list and --review-issued.

.. _pvxcert_filter:

Filter expressions
^^^^^^^^^^^^^^^^^^

``--where`` takes tests written ``field:value``. Tests join with ``and``,
``or`` and ``not``, and group with brackets. Several values for one field,
separated by ``|``, mean any of them.

.. list-table::
   :widths: 40 60
   :header-rows: 1

   * - Field
     - Tests
   * - ``id``
     - The certificate ID, ``<issuer>:<serial>``
   * - ``serial``
     - The serial number, written as digits
   * - ``issuer``
     - The issuer ID
   * - ``name``, ``org``, ``unit``, ``country``
     - The common name, organization, any one of the organizational units, and
       country of the subject. The standard authenticator puts the requester's
       host name in ``org``.
   * - ``state``
     - A status: ``UNKNOWN``, ``VALID``, ``PENDING``, ``PENDING_APPROVAL``,
       ``PENDING_RENEWAL``, ``EXPIRED`` or ``REVOKED``
   * - ``type``
     - The ``Type`` column: ``CLIENT``, ``SERVER``, ``IOC``, ``CERT_AUTH``,
       ``ROOT_AUTH`` or ``UNKNOWN``
   * - ``issued``, ``expires``, ``renew_by``, ``changed``
     - The start of validity, end of validity, renewal date and last status
       change, against a date
   * - ``issued_before``, ``issued_after``, ``expires_before``,
       ``expires_after``, ``renew_before``, ``renew_after``,
       ``changed_before``, ``changed_after``
     - The same four dates, before or after a date or a period

Text matches without regard to case, and ``*`` matches any run of characters.
A value between slashes, such as ``/beam.*line/``, is a regular expression that
may match anywhere in the value. Quote a value that contains a space.

A date is ``2026-07-31``, which on ``issued``, ``expires``, ``renew_by`` or
``changed`` means that whole day, or ``'2026-07-31 10:31:21'``, both in
Coordinated Universal Time. A period is a number and a unit letter, as in a
:ref:`duration string <duration_strings>`, and works only on the ``_before``
and ``_after`` fields: ``expires_before:30d`` means before 30 days from now,
and ``issued_after:7d`` means after 7 days ago.

Examples
^^^^^^^^

**Check certificate status:**

.. code-block:: shell

   # Read a keychain file and query the status of its certificate
   pvxcert -f ~/.config/pva/1.5/client.p12

   # Query a password-protected keychain file
   pvxcert -p -f /path/to/server.p12

   # Query by certificate ID (issuer:serial)
   pvxcert a63069fa:10725356834836835769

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

A query by certificate ID prints the status part only:

.. code-block:: text

   Certificate Status:
   ============================================
   Certificate ID: a63069fa:10725356834836835769
   Status        : VALID
   Status Issued : 2026-12-14 16:24:45 UTC
   Status Expires: 2026-12-14 16:54:45 UTC
   --------------------------------------------

A revoked certificate adds a ``Revocation Date:`` line. If the keychain file
cannot be read, or its certificate has no status PV, ``pvxcert`` prints
``Not configured: <reason>`` under an ``Online Certificate Status:`` heading
and exits ``0``.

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

**List certificates:**

.. code-block:: shell

   # List every certificate the certificate manager holds
   pvxcert --list

   # List the certificates waiting for approval, as comma-separated values
   pvxcert --list --pending --format csv

   # List the valid certificates that expire within 30 days
   pvxcert --list --expiring 30d

   # List the certificates of two organizations that expire within 30 days
   pvxcert --list --where "(org:SLAC or org:LBNL) and expires_before:30d"

Output of ``pvxcert --list`` run by an administrator:

.. code-block:: text

   Certificate                    Type       Subject                                                                                    Status            Expires                  Issued                   Status changed           Renew by                 Request
   a63069fa:10725356834836835769  CLIENT     CN=alice,O=host.example.org,C=US                                                           PENDING_APPROVAL  2027-06-14 16:13:04 UTC  2026-12-14 16:13:04 UTC  2026-12-14 16:13:04 UTC  2027-06-14 16:13:04 UTC  SEJYGWCM57PBEPN7
   a63069fa:14865779474896448473  IOC        CN=PVACMS Service,OU=EPICS PVA Certificate Management Service,O=certs.epics.org,C=US       VALID             2030-12-14 16:12:56 UTC  2026-12-14 16:12:56 UTC  2026-12-14 16:12:56 UTC  2030-12-14 16:12:56 UTC
   a63069fa:04178412689859943452  CLIENT     CN=admin,C=US                                                                              VALID             2027-06-14 16:12:56 UTC  2026-12-14 16:12:56 UTC  2026-12-14 16:12:56 UTC  2027-06-14 16:12:56 UTC
   a63069fa:07309106434483814638  CERT_AUTH  CN=EPICS Root Certificate Authority,OU=EPICS Certificate Authority,O=certs.epics.org,C=US  VALID             2030-12-14 16:12:56 UTC  2026-12-14 16:12:56 UTC  2026-12-14 16:12:56 UTC  2030-12-14 16:12:56 UTC
   a63069fa:07309106434483814638  ROOT_AUTH  CN=EPICS Root Certificate Authority,OU=EPICS Certificate Authority,O=certs.epics.org,C=US  VALID             2030-12-14 16:12:56 UTC  2026-12-14 16:12:56 UTC  2026-12-14 16:12:56 UTC  2030-12-14 16:12:56 UTC  SELF

The ``Request`` column shows the request identifier without hyphens. The last
row is the trust anchor, ``ROOT_AUTH``. When the certificate manager issued its
own root, the root also appears as a ``CERT_AUTH`` certificate, and an
administrator sees ``SELF`` in the anchor row's ``Request`` column.

**Administrative operations:**

.. code-block:: shell

   # Approve a certificate waiting for approval
   pvxcert -A a63069fa:10725356834836835769

   # Deny a certificate waiting for approval
   pvxcert -D a63069fa:10725356834836835769

   # Revoke a certificate
   pvxcert -R a63069fa:10725356834836835769

A successful operation prints, for example:

.. code-block:: text

   Approve ==> CERT:STATUS:a63069fa:10725356834836835769 ==> Completed Successfully

.. note::

   Approving and denying require ``WRITE`` access at level 1 in the
   :ref:`pvacms` access security file. Revoking is also allowed to the holder
   of the certificate, identified by its common name, but not to an
   administrator for their own certificate.

An administrator who revokes their own certificate is refused, and ``pvxcert``
exits ``1``:

.. code-block:: text

   Revoke ==> CERT:STATUS:a63069fa:04178412689859943452
   2026-12-14T17:24:45.965342000 ERR cms.certs.tool REVOKED Admin Self-Revoke not permitted on a63069fa:4178412689859943452 by TLS x509:a63069fa:4178412689859943452:EPICS Root Certificate Authority/admin@127.0.0.1:65501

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

``--review-issued`` asks only about certificates in ``PENDING_APPROVAL``, ``PENDING`` or
``VALID``. It lists any other with the reason, and never asks about it. An administrator's own
certificate is offered like any other, and the certificate manager's refusal is reported against
it.

.. code-block:: shell

   # Work through the certificates waiting for a decision
   pvxcert --review-pending

   # Work through the certificates issued to one host
   pvxcert --review-issued --where "org:cage.epics.org and state:VALID"

An administrator sees the request identifier of each certificate waiting for a decision, in the
same form :ref:`authnstd_tool` gave the person who asked for it. The certificate creation request
travels in clear text, so compare the identifier on screen against the one the requester sent you
before approving.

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
     - A review could not write at least one of the changes; each failure is
       listed.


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

.. _authn_common_options:

Options common to the authenticators
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

``authnstd``, ``authnkrb`` and ``authnldap`` each ask :ref:`pvacms` for a
certificate and write it, with its private key, to a keychain file. They share
these options:

.. list-table::
   :widths: 30 70
   :header-rows: 1

   * - Option
     - Description
   * - ``-u``, ``--cert-usage`` ``<usage>``
     - ``client`` (the default), ``server`` or ``ioc``. A ``client``
       certificate is written to ``EPICS_PVA_TLS_KEYCHAIN``, by default
       ``${XDG_CONFIG_HOME}/pva/1.5/client.p12``. A ``server`` or ``ioc``
       certificate is written to ``EPICS_PVAS_TLS_KEYCHAIN``, or to
       ``EPICS_PVA_TLS_KEYCHAIN`` if that is not set, by default
       ``${XDG_CONFIG_HOME}/pva/1.5/server.p12``. Any other value exits ``13``.
   * - ``-i``, ``--issuer`` ``<issuer_id>``
     - The certificate authority to ask, written as described in
       :ref:`authority_identifiers`. Replaces ``EPICS_PVA_AUTH_ISSUER`` and
       ``EPICS_PVAS_AUTH_ISSUER``. An authority the keychain does not hold must
       be named by all 40 digits of its ``Issuer SKID``.
   * - ``-t``, ``--time`` ``<duration>``
     - The lifetime to ask for, as a :ref:`duration string <duration_strings>`;
       a number alone means minutes. Replaces
       ``EPICS_PVA_AUTH_CERT_VALIDITY_MINS``. Without either, or where custom
       durations are disallowed, PVACMS uses its default for the usage.
   * - ``--cert-pv-prefix`` ``<prefix>``
     - The prefix of the PVACMS PVs. Default ``EPICS_PVA_CERT_PV_PREFIX``, else
       ``CERT``.
   * - ``-s``, ``--no-status``
     - Ask for a certificate without a status PV, as
       ``EPICS_PVA_AUTH_NO_STATUS=YES`` does. PVACMS may ignore the request.
   * - ``--force``
     - Ask for a new certificate even when the keychain holds one that has not
       expired. Without it, the tool warns
       ``<keychain>: Valid certificate found: Use `--force` flag to overwrite``
       and exits ``0``, or with ``-D`` monitors that certificate if it has a
       status PV.
   * - ``-D``, ``--daemon``
     - Keep running after the certificate is issued: monitor its status, renew
       it when PVACMS reports that renewal is due, and ask for a new one if it
       is revoked or expired. Exits ``15`` if the certificate has no renewal
       date before it expires.
   * - ``--add-config-uri``
     - Add the configuration URI extension to the certificate, as ``-D`` does,
       without staying running.
   * - ``-v``, ``--verbose``
     - Print the effective configuration and log progress.
   * - ``-d``, ``--debug``
     - Log debug messages from the authenticator.
   * - ``-V``, ``--version``
     - Print the version and exit. Given with any other option, exits ``10``.
   * - ``-h``, ``--help``
     - Print help and exit.

Before writing a keychain file, the tool renames an existing one to
``<name>.<yymmddHHMM>.p12``. Other failures, including a refused request,
exit ``255``.

.. _authority_identifiers:

How an authority identifier is written
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

The authenticators' ``-i``/``--issuer`` option and the ``EPICS_PVA_AUTH_ISSUER``
and ``EPICS_PVAS_AUTH_ISSUER`` variables take an authority identifier as
hexadecimal digits, with colons and hyphens ignored and capitals folded, so all
of these name the same authority:

.. code-block:: text

   807feda5
   807feda5e03690086b8d04be73a7ca68495afaee
   807FEDA5E03690086B8D04BE73A7CA68495AFAEE
   80:7F:ED:A5:E0:36:90:08:6B:8D:04:BE:73:A7:CA:68:49:5A:FA:EE

``authnkrb --issuer`` and ``authnldap --issuer`` take one identifier, and ignore
spaces and tabs in it too. ``authnstd --issuer`` and the two variables take a
list separated by spaces, tabs or commas, with the authority to ask first.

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

|terminal| authnstd: Standard authenticator
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Obtain a client, server, or IOC certificate using self-declared credentials
(username and hostname).  Certificates start in ``PENDING_APPROVAL`` unless
the site policy bypasses approval for this usage type.

A keychain that holds no certificate authority must name one with ``--issuer``
or ``EPICS_PVA_AUTH_ISSUER``, giving the ``Issuer SKID`` from the PVACMS banner
in full. Otherwise every authenticator refuses before sending anything, and
exits ``255``:

.. code-block:: text

   2026-12-14T17:13:04.678400000 ERR cms.auth.common No trusted issuer available: specify the expected issuer with --issuer (or EPICS_PVA_AUTH_ISSUER), or pre-provision a keychain containing the certificate authority to trust (authnstd --trust-anchor --issuer <id>). This prevents silently trusting an authority delivered over an untrusted channel.

See the authnstd section in :doc:`/programmers-ref/spva-authentication`
for full details, including prior-approval inheritance behaviour.

Besides the :ref:`common options <authn_common_options>`, ``authnstd`` takes:

.. list-table::
   :widths: 30 70
   :header-rows: 1

   * - Option
     - Description
   * - ``-n``, ``--name`` ``<name>``
     - The common name. Default ``EPICS_PVA_AUTH_NAME``, else the logged-in
       username.
   * - ``-o``, ``--organization`` ``<organization>``
     - The organization. Default ``EPICS_PVA_AUTH_ORGANIZATION``, else the host
       name.
   * - ``--ou`` ``<unit>``
     - An organizational unit. Give it more than once to name a unit inside
       another, innermost first; see the note below. Default
       ``EPICS_PVA_AUTH_ORGANIZATIONAL_UNIT``, else none. A unit given twice, or
       one containing ``;``, exits ``15``.
   * - ``-c``, ``--country`` ``<country>``
     - The country. Default ``EPICS_PVA_AUTH_COUNTRY``, else ``US``.
   * - ``-i``, ``--issuer`` ``<issuer_ids>``
     - One or more authorities, given once as one argument. The first is asked
       for the certificate; the others become trust anchors only when the
       keychain holds none yet. Giving the option twice, or a value that is not
       an identifier, exits ``16``.
   * - ``-a``, ``--trust-anchor``
     - Ask for no certificate. Replace the keychain's trust anchors with the
       roots of the authorities that ``--issuer`` or ``EPICS_PVA_AUTH_ISSUER``
       names, and keep any certificate the keychain holds. Exits ``14`` if no
       authority is named, one is refused or does not answer, or the
       certificate held would no longer verify.

For a ``server`` certificate, ``EPICS_PVAS_AUTH_NAME``,
``EPICS_PVAS_AUTH_ORGANIZATION``, ``EPICS_PVAS_AUTH_ORGANIZATIONAL_UNIT`` and
``EPICS_PVAS_AUTH_COUNTRY`` come before the variables in the table.

.. code-block:: shell

   export EPICS_PVA_AUTH_ISSUER=a63069fad41ee40ae04a54554d952755ba38997b

   # Create a client certificate for the current user
   authnstd

   # Create a server certificate for IOC1 at KLYS LI01
   authnstd -u server -n IOC1 -o "KLYS:LI01:10" --ou "FACET"

   # Name a unit inside another unit: innermost first, so staff is inside beamline
   authnstd -u client -n visitor -o lbnl --ou staff --ou beamline

   # Put only the authority's trust anchor in the keychain, asking for no certificate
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

``authnstd --trust-anchor`` prints the following, and lists the anchors only
when they change:

.. code-block:: text

   Trust Anchor retrieved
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

|terminal| authnkrb: Kerberos authenticator
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Obtain a certificate using an existing Kerberos ticket.  Run ``kinit``
first to obtain a ticket, then run ``authnkrb``.

The certificate's common name is the name part of your Kerberos principal, and
its organization is the realm: ``greg@SLAC.STANFORD.EDU`` gets ``CN=greg`` and
``O=SLAC.STANFORD.EDU``. PVACMS checks the request with Kerberos, issues the
certificate ``VALID``, and sets its renewal date to when the ticket expires, if
that comes before the certificate expires.
pvxs-cms builds ``authnkrb``, and the matching check into PVACMS, only with
``PVXS_ENABLE_KRB_AUTH = YES``.

See the authnkrb section in :doc:`/programmers-ref/spva-authentication`
for full details.

Besides the :ref:`common options <authn_common_options>`, where ``--issuer``
takes one identifier, ``authnkrb`` takes:

.. list-table::
   :widths: 30 70
   :header-rows: 1

   * - Option
     - Description
   * - ``--krb-validator`` ``<service>``
     - The PVACMS Kerberos service. ``authnkrb`` asks for a service ticket for
       ``<service>/cluster@<realm>``. Default
       ``EPICS_AUTH_KRB_VALIDATOR_SERVICE``, else ``pvacms``.
   * - ``--krb-realm`` ``<realm>``
     - The realm of that service. Default ``EPICS_AUTH_KRB_REALM``, else the
       realm of your ticket.

.. code-block:: shell

   kinit -l 24h greg@SLAC.STANFORD.EDU
   export EPICS_PVA_AUTH_ISSUER=a63069fad41ee40ae04a54554d952755ba38997b

   # Create a client certificate
   authnkrb

   # Ask the PVACMS service pvacms/cluster@EPICS.ORG
   authnkrb --krb-realm EPICS.ORG

   # Create a server certificate
   authnkrb -u server

.. _authnldap_tool:

|terminal| authnldap: LDAP authenticator
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Obtain a certificate by signing in to a Lightweight Directory Access Protocol
(LDAP) directory. ``authnldap`` binds as ``uid=<name>,ou=People,dc=...`` with
your password, and writes the request's public key to that entry's
``epicsPublicKey`` attribute. PVACMS reads the key back to check the request's
signature, and issues the certificate ``VALID``. pvxs-cms builds
``authnldap``, and the matching check into PVACMS, only with
``PVXS_ENABLE_LDAP_AUTH = YES``.

See the authnldap section in :doc:`/programmers-ref/spva-authentication`
for full details.

Besides the :ref:`common options <authn_common_options>`, where ``--issuer``
takes one identifier, ``authnldap`` takes:

.. list-table::
   :widths: 30 70
   :header-rows: 1

   * - Option
     - Description
   * - ``-n``, ``--name`` ``<name>``
     - The directory user, ``uid=<name>``, and the certificate's common name.
       Default as for ``authnstd``.
   * - ``-o``, ``--organization`` ``<organization>``
     - The directory domain and the certificate's organization: ``epics.org``
       means ``dc=epics,dc=org``. Default as for ``authnstd``.
   * - ``-p``, ``--password`` ``<password>``
     - The directory password. Without it, ``authnldap`` prompts
       ``Enter password for <name>@<organization>:``.
   * - ``--ldap-host`` ``<host>``
     - The directory server. Default ``EPICS_AUTH_LDAP_HOST``, else
       ``localhost``.
   * - ``--ldap-port`` ``<port>``
     - The directory port. Default ``EPICS_AUTH_LDAP_PORT``, else ``389``.

.. code-block:: shell

   export EPICS_PVA_AUTH_ISSUER=a63069fad41ee40ae04a54554d952755ba38997b

   # Prompt for the directory password
   authnldap

   # Give the password on the command line, for scripts
   authnldap -p secret

   # Use a specific directory server
   authnldap --ldap-host ldap.site.example.com --ldap-port 389

.. _pvxperf:

|terminal| pvxperf: GET latency and throughput benchmark
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

``pvxperf`` measures GET round-trip latency and throughput in five protocol
modes, to show what TLS and certificate status monitoring cost compared with
plain PVA. Its servers and clients run on one host and talk over the loopback
interface, and it writes its measurements as comma-separated values for other
tools to chart. ``pvxperf`` is not built on Windows or for cross-compiled
targets, and ``PVXS_ENABLE_PVXPERF = NO`` leaves it out of a build.

Protocol modes
^^^^^^^^^^^^^^

.. list-table::
   :widths: 16 24 22 20 6 12
   :header-rows: 1

   * - Mode
     - Client
     - Server
     - PV name
     - TLS
     - Certificate status
   * - ``CA``
     - Channel Access ``ca_array_get()``, or ``ca_array_get_callback()`` at
       parallelism above 1
     - ``softIoc`` or ``softIocPVA`` child process
     - ``PVXPERF:CA:BENCH``
     - No
     - No
   * - ``EPICS_PVA``
     - pvAccessCPP ``ChannelGet::get()``
     - ``softIocPVA`` child process
     - ``PVXPERF:CA:BENCH``
     - No
     - No
   * - ``PVXS_PVA``
     - pvxs ``reExecGet()``
     - In-process ``BenchmarkSource``
     - ``PVXPERF:PVXS_PVA:BENCH``
     - No
     - No
   * - ``SPVA``
     - pvxs ``reExecGet()``
     - In-process ``BenchmarkSource``
     - ``PVXPERF:SPVA:BENCH``
     - Yes
     - Not checked (``disableStatusCheck(true)``)
   * - ``SPVA_CERTMON``
     - pvxs ``reExecGet()``
     - In-process ``BenchmarkSource``
     - ``PVXPERF:SPVA_CERTMON:BENCH``
     - Yes
     - Monitored through a PVACMS

``CA`` and ``EPICS_PVA`` read from an IOC in a child process, so their requests
travel over real connections. They share one IOC: ``softIocPVA`` if
``EPICS_PVA`` is among the modes or ``--pvxs-server external`` uses
``softIocPVA``, and ``softIoc`` otherwise.

With ``--pvxs-server external``, the pvxs modes also use an IOC child process
instead of ``BenchmarkSource``. ``SPVA`` and ``SPVA_CERTMON`` use
``softIocPVX`` with ``PVXPERF:PVXS:BENCH``. ``PVXS_PVA`` uses the
``softIocPVA`` child and ``PVXPERF:CA:BENCH``, unless
``--pvxs-external-ioc softIocPVX`` gives it ``softIocPVX`` too. Each IOC
serves a waveform record of doubles as long as the largest value in
``--sizes``. ``pvxperf`` gives the ``softIocPVX`` child the keychain of the
``SPVA`` modes, from ``--keychain`` or ``--setup-cms``, in
``EPICS_PVAS_TLS_KEYCHAIN``; without either, the child uses the keychain in
the environment it inherits.

``BenchmarkSource`` is a
:doc:`pvxs::server::Source </maintainer-docs/api-reference-pvxs-server-source>`
that serves an ``NTScalar`` with a ``Float64A`` ``value`` and two more fields.
Unlike a
:doc:`pvxs::server::SharedPV </maintainer-docs/api-reference-pvxs-server-sharedpv>`,
which replies with a copy of a stored value, it builds a new reply for each GET.
The reply sets the two fields and leaves ``value`` empty:

- ``benchCounter`` (``UInt64``): incremented on every GET
- ``benchTimestampNs`` (``Int64``): ``steady_clock`` time, in nanoseconds,
  when the server handled the GET

Command-line options
^^^^^^^^^^^^^^^^^^^^

.. code-block:: text

   pvxperf [options]           Run benchmarks
   pvxperf -h                  Show help
   pvxperf -V                  Print version

.. list-table::
   :widths: 32 50 18
   :header-rows: 1

   * - Option
     - Description
     - Default
   * - ``--modes`` ``<list>``
     - Comma-separated modes: ``ca``, ``epics_pva``, ``pvxs_pva``, ``spva``
       and ``spva_certmon``, in lower or upper case
     - All five
   * - ``--sizes`` ``<list>``
     - Comma-separated array sizes, in doubles
     - ``1,10,100,1000,10000,100000``
   * - ``--parallelism`` ``<list>``
     - Comma-separated numbers of GETs to send together
     - ``1,1000``
   * - ``--samples`` ``<N>``
     - Timed samples for each data point
     - ``1000``
   * - ``--warmup`` ``<N>``
     - Warm-up before the samples, discarded. At parallelism 1, ``N`` GETs.
       At higher parallelism, ``N`` batches in ``CA`` and ``EPICS_PVA``, and
       ``N`` divided by the parallelism, at least 5, in the pvxs modes.
     - ``100``
   * - ``--output`` ``<file>``
     - File for the GET results
     - Standard output
   * - ``--pvxs-server`` ``<mode>``
     - Server for the pvxs modes: ``in-process`` or ``external``
     - ``in-process``
   * - ``--pvxs-external-ioc`` ``<type>``
     - With ``--pvxs-server external``, the IOC that serves ``PVXS_PVA``:
       ``softIocPVA`` or ``softIocPVX``
     - ``softIocPVA``
   * - ``--pvxs-exec-wait``
     - At parallelism 1, time a whole ``get().exec()->wait()`` for each pvxs
       GET instead of ``reExecGet()``
     -
   * - ``--keychain`` ``<path>``
     - TLS keychain for the ``SPVA`` and ``SPVA_CERTMON`` client and in-process
       server. Without it or ``--setup-cms``, ``pvxperf`` skips those modes.
     -
   * - ``--setup-cms``
     - Start a PVACMS for ``SPVA_CERTMON``, and provision keychains for the
       ``SPVA`` modes; see :ref:`cms_bootstrap`
     -
   * - ``--external-cms``
     - Use a PVACMS that is already running for ``SPVA_CERTMON``; see
       :ref:`cms_bootstrap`
     -
   * - ``--cms-db``, ``--cms-keychain``, ``--cms-acf`` ``<path>``
     - Database, PVACMS keychain and ACF file for the PVACMS that
       ``--setup-cms`` starts
     - In its temporary directory
   * - ``--benchmark-phases``
     - After the GET benchmark, time the connection phases
     -
   * - ``--phase-iterations`` ``<N>``
     - Iterations for each mode in phase timing
     - ``50``
   * - ``--phase-output`` ``<file>``
     - File for the phase timing results
     - Standard output
   * - ``-d``, ``--debug``
     - Set ``PVXS_LOG`` to ``pvxs.*=DEBUG``
     -
   * - ``-v``, ``--verbose``
     - Accepted; has no effect
     -
   * - ``-V``, ``--version``
     - Print the pvxs, EPICS, libevent and OpenSSL versions, and exit
     -
   * - ``-h``, ``--help``
     - Print help, including the IOC paths compiled in, and exit
     -

Example
^^^^^^^

The following command runs all five modes at four levels of parallelism, times
the connection phases, and writes both sets of results to files:

.. code-block:: shell

   pvxperf --setup-cms \
       --modes ca,epics_pva,pvxs_pva,spva,spva_certmon \
       --sizes 1,10,100,1000,10000,100000 \
       --parallelism 1,10,100,1000 \
       --samples 1000 --warmup 100 \
       --output pvxperf_get_results.csv \
       --benchmark-phases --phase-iterations 50 \
       --phase-output pvxperf_phases.csv

.. _benchmark_methodology:

How pvxperf measures
^^^^^^^^^^^^^^^^^^^^

A data point is one mode, array size and parallelism. For each data point,
``pvxperf``:

1. Sets up the GET operations once. In the pvxs modes, unless
   ``--pvxs-exec-wait`` applies, each operation is created with
   ``autoExec(false)``, so each ``reExecGet()`` sends one request and waits for
   one reply.
2. Sends warm-up GETs and discards them.
3. Takes ``--samples`` timed samples. At parallelism 1, a sample is the time of
   one GET. At higher parallelism, ``pvxperf`` sends one GET on each of
   ``parallelism`` operations at once. A sample is then the time for the whole
   batch divided by ``parallelism``, except in ``CA``, where it is the median
   time from sending the batch to each reply.
4. Writes each sample to the GET results, and prints to standard error the
   median, mean, 25th, 75th and 99th percentiles, minimum, maximum, coefficient
   of variation, and the throughput the median gives.

After the last data point, ``pvxperf`` prints a summary table to standard
error.

Every mode receives ``array_size`` elements. Before each ``array_size``,
``pvxperf`` resizes the IOC waveform to it, and the in-process servers send an
array of that size. A mode whose IOC waveform cannot be resized skips that
``array_size`` with a warning.

Output files
^^^^^^^^^^^^

The GET results have one row per sample:

.. code-block:: text

   protocol,array_size,parallelism,iteration,gets_per_second,per_getter_gets_per_second,total_gets,duration_seconds

.. list-table::
   :widths: 35 65
   :header-rows: 1

   * - Column
     - Value, for a sample of ``t`` microseconds
   * - ``protocol``
     - The mode, in upper case
   * - ``array_size``
     - The data point's array size
   * - ``parallelism``
     - The number of GETs sent together
   * - ``iteration``
     - The sample number, from 1 to ``--samples``
   * - ``gets_per_second``
     - ``parallelism * 1000000 / t``
   * - ``per_getter_gets_per_second``
     - ``1000000 / t``
   * - ``total_gets``
     - ``parallelism``
   * - ``duration_seconds``
     - ``t * parallelism / 1000000``

At parallelism above 1, ``t`` is the batch time divided by ``parallelism`` in
every mode but ``CA``, so ``per_getter_gets_per_second`` is the rate of the
whole batch, and ``duration_seconds`` is the batch time.

The phase timing results have one row per phase per iteration:

.. code-block:: text

   test_type,protocol,iteration,phase,duration_us

.. list-table::
   :widths: 25 75
   :header-rows: 1

   * - Column
     - Value
   * - ``test_type``
     - Always ``connection_phase``
   * - ``protocol``
     - ``PVXS_PVA``, ``SPVA`` or ``SPVA_CERTMON``
   * - ``iteration``
     - The iteration number, from 1 to ``--phase-iterations``
   * - ``phase``
     - ``search``, ``tcp_connect``, ``validation``, ``create_channel`` or
       ``total``
   * - ``duration_us``
     - The duration in microseconds, or ``0`` for every phase of an iteration
       whose log messages were incomplete

Connection phase timing
^^^^^^^^^^^^^^^^^^^^^^^

With ``--benchmark-phases``, after the GET benchmark ``pvxperf`` times the
stages of making a connection in ``PVXS_PVA``, ``SPVA`` and ``SPVA_CERTMON``,
and skips ``CA`` and ``EPICS_PVA``. Each iteration starts a new server for
``PVXPERF:PHASE`` and a new client, subscribes to the PV, waits for the first
update, and cancels the subscription.

``pvxperf`` sets the ``pvxs.st.cli`` (state changes) and ``pvxs.cli.io``
(search ticks and protocol messages) loggers to debug level, captures their
messages with ``errlogAddListener()``, and takes each phase from the message
timestamps:

.. list-table::
   :widths: 20 30 50
   :header-rows: 1

   * - Phase
     - Starts at
     - Ends at
   * - ``search``
     - The first ``Search tick`` message
     - The channel's ``Connecting`` state
   * - ``tcp_connect``
     - ``Connecting``
     - The connection's ``Connected`` state, after the TLS handshake in the
       ``SPVA`` modes
   * - ``validation``
     - ``Connected``
     - ``Validated``, when the client answers the server's connection
       validation message
   * - ``create_channel``
     - ``Validated``
     - The channel's ``Active`` state. With certificate status monitoring,
       this includes waiting for certificate status.
   * - ``total``
     - The first ``Search tick`` message
     - ``Active``

In the ``SPVA`` modes, ``pvxperf`` stops with an error if a connection is made
without TLS. In ``SPVA_CERTMON``, the inner certificate status clients log the
same kinds of message, so ``pvxperf`` counts channel messages only for
``PVXPERF:`` PVs, and connection messages only for the benchmark server's own
ports. At the end, it prints the mean of each phase for each mode to
standard error, with the difference from the first of ``PVXS_PVA``, ``SPVA``
and ``SPVA_CERTMON`` that it measured.

.. _cms_bootstrap:

PVACMS for SPVA_CERTMON
^^^^^^^^^^^^^^^^^^^^^^^

``SPVA_CERTMON`` needs a PVACMS. ``pvxperf`` skips the mode unless you give
``--setup-cms`` or ``--external-cms``.

With ``--setup-cms``, ``pvxperf`` provisions its own PVACMS and keychains:

1. Creates a directory ``/tmp/pvxperf-cms-XXXXXX`` for the PVACMS files.
2. Starts ``pvacms`` on ``127.0.0.1``, with ``EPICS_PVAS_BROADCAST_PORT=15076``,
   ``EPICS_PVAS_SERVER_PORT=15075`` and ``EPICS_PVAS_TLS_PORT=15076``:

   .. code-block:: shell

      pvacms --certs-dont-require-approval \
        -c <dir>/cert_auth.p12 -d <dir>/certs.db \
        -p <dir>/pvacms.p12 --acf <dir>/pvacms.acf \
        -a <dir>/admin.p12

3. Waits up to 30 seconds for a GET of ``CERT:ROOT`` to succeed.
4. Copies the trust anchor file that PVACMS wrote, ``<dir>/trust_anchor.p12``,
   to ``<dir>/server.p12`` and ``<dir>/client.p12``, then runs
   ``authnstd -n pvxperf-server -u server`` and
   ``authnstd -n pvxperf-client -u client``, which add the certificates to them.
5. Uses those keychains for the ``SPVA`` modes, unless ``--keychain`` names
   one.
6. At the end of the run, stops PVACMS with ``SIGTERM`` and removes the
   directory.

``pvxperf`` runs ``pvacms`` and ``authnstd`` from ``PATH``.

With ``--external-cms``, ``pvxperf`` uses a PVACMS that is already running. It
looks for it with the client settings from the environment, and skips
``SPVA_CERTMON`` if a GET of ``CERT:ROOT`` fails within 10 seconds. The
in-process ``SPVA_CERTMON`` server and client reach that PVACMS only through
``EPICS_PVA_NAME_SERVERS``, so set it to the PVACMS address, as in
``EPICS_PVA_NAME_SERVERS=127.0.0.1:5075``. Without it, ``pvxperf`` stops with
``Error: pvxs GET INIT timeout for PVXPERF:SPVA_CERTMON:BENCH`` and exits ``1``.

Addresses and ports
^^^^^^^^^^^^^^^^^^^

The in-process servers listen on ``127.0.0.1``, on broadcast and server ports
the system assigns. In the ``SPVA`` modes they also listen for TLS on port 5076,
or on a port the system assigns if 5076 is in use.

A pvxs server or client with TLS configured starts an inner client, with TLS
off, to read certificate status. A server's inner client searches the server's
beacon destinations, so for ``SPVA_CERTMON`` with ``--setup-cms``, ``pvxperf``
adds ``127.0.0.1:15076`` to them, and the inner client finds the PVACMS child.
The ``softIocPVX`` child gets the same beacon destination.
With ``--external-cms``, the phase timing server for ``SPVA_CERTMON`` takes its
settings from the environment instead.

.. list-table::
   :widths: 40 20 20 20
   :header-rows: 1

   * - Component
     - Broadcast port
     - Server port
     - TLS port
   * - PVACMS child
     - 15076
     - 15075
     - 15076
   * - In-process benchmark server
     - Assigned
     - Assigned
     - 5076, or assigned

IOC programs
^^^^^^^^^^^^

``pvxperf`` runs the IOC programs from paths compiled in from the
``EPICS_BASE``, ``PVXS`` and ``EPICS_HOST_ARCH`` of its build. ``pvxperf --help``
prints them:

.. list-table::
   :widths: 25 75
   :header-rows: 1

   * - Program
     - Path
   * - ``softIoc``
     - ``$(EPICS_BASE)/bin/$(EPICS_HOST_ARCH)/softIoc``
   * - ``softIocPVA``
     - ``$(EPICS_BASE)/bin/$(EPICS_HOST_ARCH)/softIocPVA``
   * - ``softIocPVX``
     - ``$(PVXS)/bin/$(EPICS_HOST_ARCH)/softIocPVX``
