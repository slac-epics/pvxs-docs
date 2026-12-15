.. _quick_start_gw:

|guide| Quick Start Gateway
==================================================

This quick start runs a Secure PVAccess gateway in a demonstration laboratory on a local
Kubernetes cluster. You build the laboratory from source, issue certificates to its services and
users, and then reach its PVs from a workstation outside, through a gateway that carries TLS and
nothing else.

The laboratory is ``simple-with-gateway``, one of four in the ``example/kubernetes`` directory of
the `pvxs-cms repository <https://github.com/slac-epics/pvxs-cms/tree/main/example/kubernetes>`_.
Its gateway is ``pvagw`` from p4p, and its certificates come from the Standard Authenticator,
``authnstd``, which :ref:`quick_start_std` introduces.

See :ref:`secure_pvaccess` for general documentation on Secure PVAccess.

Other quick start guides:

- :ref:`quick_start`
- :ref:`quick_start_std`
- :ref:`quick_start_krb`
- :ref:`quick_start_ldap`

|learn| You will learn
******************************

- :ref:`How to build the laboratory and create its cluster <spva_qs_gw_build>`
- :ref:`How to bring up the gateway laboratory <spva_qs_gw_deploy>`
- :ref:`How to issue and approve certificates for the gateway, the IOCs, and the users <spva_qs_gw_certs>`
- :ref:`How a workstation outside gets a trust anchor and an identity <spva_qs_gw_external>`
- :ref:`How the gateway and the IOC each decide whether a write proceeds <spva_qs_gw_access>`

The laboratory
******************************

The laboratory runs in the Kubernetes namespace ``spva-lab``. Each place in it is a Deployment:

.. list-table::
   :header-rows: 1
   :widths: 15 22 63

   * - Place
     - Deployment
     - What it is
   * - ``lab-pvacms``
     - ``pvxs-lab-pvacms``
     - PVACMS. When it first starts, it creates its own certificate authority,
       ``EPICS Root Certificate Authority``.
   * - ``testioc``
     - ``pvxs-lab-testioc``
     - An IOC serving ``test:`` PVs, among them ``test:aiExample``, ``test:spec``, and
       ``test:open``.
   * - ``tstioc``
     - ``pvxs-lab-tstioc``
     - An IOC serving ``tst:`` PVs.
   * - ``gateway``
     - ``pvxs-lab-gateway``
     - The gateway, ``pvagw``. It serves TLS only, on port 5076.
   * - ``lab``
     - ``lab-client``
     - A workstation inside the laboratory, for the users ``guest`` and ``operator``.
   * - ``internet``
     - ``internet-client``
     - A workstation outside the laboratory, for the users ``guest`` and ``operator``. It starts
       with no certificate and no trust anchor.

The places reach each other as follows:

- PVACMS and the two IOCs each have a Service with the same name as their Deployment. Every place
  inside the laboratory sets ``EPICS_PVA_AUTO_ADDR_LIST`` to ``NO`` and ``EPICS_PVA_ADDR_LIST``
  to ``pvxs-lab-pvacms pvxs-lab-testioc pvxs-lab-tstioc``.
- The gateway has one Service in front of it, ``facility``, which publishes port 5076 and no
  other. The workstation outside sets ``EPICS_PVA_NAME_SERVERS`` to ``pvas://facility:5076``.
  The ``pvas://`` scheme makes it search for PVs over a TLS connection, so it finds nothing until
  it holds the laboratory's trust anchor. It also sets ``EPICS_PVA_TLS_OPTIONS`` to
  ``no_own_cert_status_check``, because it can reach PVACMS only through the gateway.
- Network policies draw the boundary. The places inside accept connections only from each other
  and from the gateway. The gateway accepts connections only from the workstation outside, on
  port 5076.

The PVACMS database and keychains, and the keychains of the IOCs, the gateway, and both ``guest``
users, are on persistent volume claims, so they survive a pod restart.

Before you begin
******************************

Install Docker, ``git``, ``zsh``, ``kind``, ``helm``, and ``kubectl``. The image build scripts run
under ``/bin/zsh``. On macOS, Docker Desktop provides Docker, and Homebrew installs the
cluster tools:

.. code-block:: shell

    brew install kind helm kubectl

If no Docker daemon answers, the laboratory commands use Podman instead. On Linux, the cluster
then runs as a rootless container, so let it outlive your session:

.. code-block:: shell

    loginctl enable-linger "$USER"

Check out the four repositories side by side, under these directory names. The image builds find
them by name:

.. code-block:: shell

    mkdir -p ~/spva && cd ~/spva
    git clone --recurse-submodules --branch main https://github.com/slac-epics/pvxs-cms.git pvxs-cms
    git clone --recurse-submodules --branch main https://github.com/slac-epics/pvxs-tls.git pvxs
    git clone --recurse-submodules --branch 7.0-secure-pvaccess https://github.com/slac-epics/epics-base-tls.git epics-base
    git clone --recurse-submodules --branch master https://github.com/slac-epics/p4p-tls.git p4p

.. _spva_qs_gw_build:

Build the laboratory and create its cluster
*******************************************

The commands on this page are shell functions in ``helpers.sh``. Load them, in bash or zsh, in
each new shell:

.. code-block:: shell

    cd ~/spva/pvxs-cms/example/kubernetes
    . ./helpers.sh

Create the cluster, build the images, and load them into the cluster:

.. code-block:: shell

    kind_create
    kbuild_images
    kload_images

- ``kind_create`` creates a cluster named ``spva-lab``, with one node, from ``kind-cluster.yaml``.
  It turns off kind's default network plugin and installs Cilium, which enforces the network
  policies. On a cluster whose network plugin does not enforce network policies, the policies
  have no effect, and any pod can connect to the IOCs.
- ``kbuild_images`` runs ``example/bootstrap.sh``, which compiles EPICS Base, pvxs, pvxs-cms, and
  p4p from your checkouts. Each image builds on the one before: ``epics-base``, ``pvxs``,
  ``pvxs-cms``, ``lab_base`` (with the system packages from ``lab_tools``), and then the
  laboratory images, among them ``idm`` (PVACMS), ``testioc``, ``tstioc``, ``gateway``, ``lab``,
  and ``internet``. The images are named ``localhost/spva/<name>:latest``. The first build takes
  a while. Each compiler process can take most of a gigabyte of memory, so on a machine with
  little memory, run ``JOBS=2 kbuild_images``.
- ``kload_images`` loads the images into the cluster, which cannot read your container runtime's
  image store.

Building the images creates no certificates. Bringing a laboratory up creates its certificate
authorities.

.. _spva_qs_gw_deploy:

Bring up the gateway laboratory
*******************************

Bring up the ``simple-with-gateway`` laboratory:

.. code-block:: shell

    kreset_topology simple-with-gateway

``kreset_topology`` does the following:

#. Removes any laboratory in the namespace ``spva-lab``, with its persistent volume claims, so
   the new one starts with no certificates.
#. Installs the Helm chart ``helm/simple-with-gateway`` as the release ``spva-lab``.
#. Waits for PVACMS to create its certificate authority, then gives every pod the authority's
   40-digit SKID in the file ``/etc/epics/issuer``. Every login shell in the laboratory reads that
   file into ``EPICS_PVA_AUTH_ISSUER``. A first certificate request needs that whole SKID, in
   ``--issuer`` or ``EPICS_PVA_AUTH_ISSUER``, unless the keychain already holds the authority.
#. Restarts the gateway after the IOCs have started.
#. Checks that PVACMS answers its administrator, that the workstation inside can read but not
   write without a certificate, and that the workstation outside cannot read.
#. Sets ``ROOT``, the issuer identifier (the first eight hexadecimal digits of the SKID), and
   ``ROOT_SKID``, the whole SKID, in your shell, and prints both.

Run ``kreset_topology`` with no argument to list the four laboratories.

Run commands in the laboratory
******************************

``krun_in`` runs a command at a place, as a person:

.. code-block:: text

    krun_in <place> as <person> [without a certificate] [--show] <command...>

In this laboratory, these people are at these places:

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Place
     - People
   * - ``lab``, ``internet``
     - ``guest`` and ``operator``.
   * - ``lab-pvacms``
     - ``admin``, the PVACMS administrator, with the keychain that PVACMS creates for it when it
       first starts.
   * - ``testioc``, ``tstioc``, ``gateway``
     - The service's own account, which holds its keychain: ``testioc``, ``tstioc`` or
       ``gateway``.

- ``without a certificate`` runs the command with an empty ``EPICS_PVA_TLS_KEYCHAIN``, so the
  person presents no certificate.
- ``--show`` prints the ``kubectl`` command instead of running it.

Two more commands help:

- ``krestart testioc`` and ``krestart tstioc`` restart the IOC inside its running pod.
  ``krestart <place> pod`` replaces a pod, and ``krestart <place> service`` restarts a
  Deployment.
- ``klab_status`` lists each place with its Deployment, how many of its pods are ready, and its
  pod's name and phase.

Check access before issuing certificates
****************************************

Without a certificate, read and write inside the laboratory, then read from outside:

.. code-block:: shell

    krun_in lab as guest without a certificate pvxget test:aiExample
    krun_in lab as guest without a certificate pvxput test:stringExample hello
    krun_in internet as guest without a certificate pvxget test:aiExample

- The read inside succeeds: the IOCs let anyone read.
- The write fails with ``Put not permitted``: the IOCs grant writes only to certificate holders.
- The read from outside fails. The gateway serves TLS only, so it serves nothing until it holds a
  certificate, and the workstation outside holds no trust anchor to check one with.

.. _spva_qs_gw_certs:

Issue certificates inside the laboratory
****************************************

Request certificates for the two users, the two IOCs, and the gateway:

.. code-block:: shell

    krun_in lab as guest       authnstd -u client
    krun_in lab as operator    authnstd -u client
    krun_in testioc as testioc authnstd -u ioc
    krun_in tstioc as tstioc   authnstd -u ioc
    krun_in gateway as gateway authnstd -u ioc

Each ``authnstd`` prints a certificate request identifier, the keychain file it wrote, and the
certificate identifier. Each certificate starts in the ``PENDING_APPROVAL`` state. The gateway
asks for an ``ioc`` certificate because it serves the workstation outside and is a client of the
IOCs, and an ``ioc`` certificate covers both. Its keychain is
``/home/gateway/.config/pva/1.5/gateway.p12``.

Approve the requests as the administrator:

.. code-block:: shell

    krun_in lab-pvacms as admin pvxcert --review-pending --all approve --yes

``--review-pending`` selects the certificates awaiting a decision, ``--all approve`` approves each
one, and ``--yes`` answers the final confirmation. Leave out ``--all approve --yes`` to see each
request, with the request identifier its requester was shown, and decide it in turn.

The IOCs and the gateway load their keychains when they start. Restart the IOCs:

.. code-block:: shell

    krestart testioc
    krestart tstioc

Then ask, from inside, which server answers:

.. code-block:: shell

    krun_in lab as operator pvxinfo -v test:aiExample | grep '^#'

Once the IOC serves TLS, the line starts with ``# TLS x509:`` and contains ``/testioc@``:
``testioc`` is the common name of the IOC's certificate. Until then, the line starts with
``# anonymous/@``. When the IOC serves TLS, restart the gateway:

.. code-block:: shell

    krestart gateway service

.. _spva_qs_gw_external:

Give the outside workstation a trust anchor and an identity
***********************************************************

The only way in is TLS, and a TLS connection needs the laboratory's trust anchor first, so the
anchor cannot cross the boundary over the network. Copy it by hand:

.. code-block:: shell

    kcopy_anchor

``kcopy_anchor`` copies ``trust_anchor.p12`` from PVACMS into the ``client.p12`` keychains of
``guest`` and ``operator`` on the workstation outside, unless a keychain already holds an
identity. PVACMS writes that file beside its certificate authority keychain. It holds the root
certificate, with no private key and no password, so you can hand it out. Check what ``guest``
holds:

.. code-block:: shell

    krun_in internet as guest pvxcert -f /home/guest/.config/pva/1.5/client.p12

``pvxcert`` reports ``No identity certificate; trust anchors only:`` and names the root.

The anchor alone is enough to read through the gateway. The workstation connects over TLS without
presenting a certificate, and the gateway forwards reads of every PV that its ``gateway.pvlist``
allows:

.. code-block:: shell

    krun_in internet as guest pvxget test:aiExample

Writing needs an identity. Request one through the gateway, and approve it:

.. code-block:: shell

    krun_in internet as guest authnstd -u client -n remote
    krun_in lab-pvacms as admin pvxcert --review-pending --all approve --yes

``authnstd`` sends the request through the gateway, over TLS, checks the answer from PVACMS
against the anchor in the keychain, and adds the new certificate to the same keychain. The
``-n remote`` option gives the certificate the common name ``remote``: PVACMS refuses a second
certificate for a subject that already holds one (``Duplicate Certificate Subject``), and the
laboratory's ``guest`` already holds one.

.. _spva_qs_gw_access:

See how the gateway and the IOC authorize a write
*************************************************

Ask, from each side, which server answers for ``test:open``:

.. code-block:: shell

    krun_in lab as operator pvxinfo -v test:open | grep '^#'
    krun_in internet as guest pvxinfo -v test:open | grep '^#'

From inside, the account after the ``/`` is ``testioc``, the IOC itself. From outside, it is
``gateway``: the TLS connection ends at the gateway, which connects to the IOC with its own
certificate. So a write from outside passes two checks:

#. The gateway checks the holder outside against ``gateway.pvlist`` and ``gateway.acf``.
#. The IOC checks the gateway against ``testioc.acf``.

Write three PVs from outside, then read the last one from inside:

.. code-block:: shell

    krun_in internet as guest pvxput test:stringExample 9
    krun_in internet as guest pvxput test:spec 9
    krun_in internet as guest pvxput test:open 9
    krun_in lab as guest without a certificate pvxget test:open

.. list-table::
   :header-rows: 1
   :widths: 20 28 28 24

   * - PV
     - Gateway group: who may write
     - IOC group: who may write
     - Result for ``remote``
   * - ``test:stringExample``
     - ``DEFAULT``: nobody
     - ``DEFAULT``: ``operator`` and ``guest``
     - Refused by the gateway
   * - ``test:spec``
     - ``SPECIAL``: ``operator``
     - ``SPECIAL``: ``operator``
     - Refused by the gateway
   * - ``test:open``
     - ``OPEN_WRITE``: any holder of a certificate from the laboratory's authority
     - ``OPEN``: any holder of a certificate from the laboratory's authority
     - Written: the read from inside shows ``9``

The gateway refuses with ``Put permission denied by gateway``. Of the three IOC groups, only
``OPEN`` accepts a write that arrives through the gateway, because its rule names no user: the
IOC sees the gateway's certificate, not the outside holder's. For a request through the gateway,
an IOC rule can name only the gateway, so name the users outside in ``gateway.acf``.

Inside, the IOC sees each user's own certificate, so its rules tell users apart:

.. code-block:: shell

    krun_in lab as operator pvxput test:spec 3
    krun_in lab as guest pvxput test:spec 3

The operator's write succeeds. The guest's write fails with ``Put not permitted``, because
``SPECIAL`` at the IOC grants writes to ``operator`` only.

The gateway's files
*******************

The gateway runs from three files in ``/home/gateway`` in its pod. Paths in this section, other
than those in the pod, are relative to ``example/kubernetes``.

- ``gateway.conf``, its configuration. ``start-gateway`` writes it when the pod starts, from the
  ConfigMap ``gateway-config`` that ``helm/simple-with-gateway/templates/configmaps.yaml``
  defines.
- ``gateway.pvlist``, which says which PVs the gateway serves, and in which access security
  group. The same ConfigMap carries it, from ``helm/simple-with-gateway/files/gateway.pvlist``.
- ``gateway.acf``, which says who may write. The ``gateway`` image holds it, from
  ``docker/gateway/gateway.acf``.

Print any of them with ``krun_in gateway as gateway cat /home/gateway/<file>``.

Configuration
-------------

This is the chart's ``gateway.conf``, with the chart's values filled in and its comment entries
removed:

.. code-block:: json

    {
      "version": 2,
      "readOnly": false,
      "clients": [
        {
          "name": "local",
          "autoaddrlist": false,
          "addrlist": "pvxs-lab-pvacms pvxs-lab-testioc pvxs-lab-tstioc",
          "tls_keychain": "/home/gateway/.config/pva/1.5/gateway.p12"
        }
      ],
      "servers": [
        {
          "name": "gateway",
          "clients": ["local"],
          "acf_client": "local",
          "statusprefix": "GW:STS:",
          "interface": ["__SERVE_ADDR__"],
          "autoaddrlist": false,
          "addrlist": "pvxs-lab-pvacms",
          "tls_keychain": "/home/gateway/.config/pva/1.5/gateway.p12",
          "EPICS_PVAS_SERVER_PORT": "NO",
          "EPICS_PVAS_TLS_PORT": "5076",
          "bcastport": "5076",
          "access": "gateway.acf",
          "pvlist": "gateway.pvlist"
        },
        {
          "name": "downstream_status",
          "clients": [],
          "interface": ["127.0.0.1"],
          "serverport": "0",
          "statusprefix": "GW:STS:"
        }
      ]
    }

- ``readOnly``: ``false`` lets ``gateway.acf`` grant writes. ``true`` refuses every write.
- ``clients``: the gateway's side that faces the laboratory. ``addrlist`` names the Services of
  PVACMS and both IOCs, ``autoaddrlist`` set to ``false`` turns off broadcast discovery, and
  ``tls_keychain`` is the identity the gateway presents to the IOCs.
- The ``gateway`` server faces the workstation outside:

  - ``interface``: ``start-gateway`` replaces ``__SERVE_ADDR__`` with the pod's own address on the
    subnet that ``GATEWAY_SERVE_SUBNET`` names, ``192.168.``.
  - ``EPICS_PVAS_SERVER_PORT``: ``NO`` closes the plaintext listener. The gateway passes each key
    that starts with ``EPICS_PVA`` to pvxs unchanged.
  - ``EPICS_PVAS_TLS_PORT`` and ``bcastport``: port 5076, for TLS and for searches.
  - ``tls_keychain``: the identity the gateway presents to the workstation outside, from the same
    keychain.
  - ``addrlist``: where the server sends beacons, and where it asks PVACMS for certificate status.
  - ``access`` and ``pvlist``: file names relative to the directory of ``gateway.conf``.
  - ``acf_client``: the client the gateway uses to read the ``INP`` inputs of ``gateway.acf``.
  - ``statusprefix``: the prefix of the gateway's status PVs.

- The ``downstream_status`` server serves only the status PVs, on ``127.0.0.1``.

Because the gateway serves TLS without ``client_cert=require``, it logs this warning when it
starts: ``tls-only transport active without client_cert=require -- anonymous TLS clients will still be accepted``.
A client without a certificate can connect, and ``gateway.acf`` decides what it may write.

PV list
-------

These are the lines of ``gateway.pvlist``, without its comments:

.. code-block:: text

    test:.* ALLOW
    tst:.* ALLOW
    test:spec ALLOW SPECIAL
    test:open ALLOW OPEN_WRITE
    CERT:CREATE(?::.*)? ALLOW CERT_CREATE
    CERT:STATUS(?::.*)? ALLOW CERT_STATUS
    CERT:LIST:ALL ALLOW CERT_STATUS
    CERT:LIST:EXPIRING ALLOW CERT_STATUS

- Each line is a regular expression, ``ALLOW``, and an access security group. A line without a
  group uses ``DEFAULT``.
- When several lines match a PV, the last one decides, so ``test:spec`` is in ``SPECIAL``.
- The gateway serves only the PVs that some line matches.
- The ``CERT:`` lines let the workstation outside request certificates, and read certificate
  status and the certificate lists. ``CERT:LIST:PENDING_APPROVAL`` is not among them: decide
  requests at PVACMS, with the administrator's own certificate. ``CERT_STATUS`` grants no writes,
  so the gateway also refuses approvals and revocations.

Access security file
--------------------

This is the start of ``gateway.acf``, without its comments:

.. code-block:: text

    AUTHORITY(EPICS_CA, "EPICS Root Certificate Authority")

    UAG(USERS) {
        "guest",
        "operator",
        "remote"
    }

    UAG(SPECIAL_USERS) {
        "operator"
    }

    ASG(SPECIAL) {
        RULE(1,READ) {
            UAG(USERS)
            AUTHORITY(EPICS_CA)
            PROTOCOL(TLS)
            METHOD(X509)
        }
        RULE(1,WRITE,TRAPWRITE) {
            UAG(SPECIAL_USERS)
            AUTHORITY(EPICS_CA)
            PROTOCOL(TLS)
            METHOD(X509)
        }
    }

    ASG(OPEN_WRITE) {
        RULE(1,READ) {
            AUTHORITY(EPICS_CA)
            PROTOCOL(TLS)
            METHOD(X509)
        }
        RULE(1,WRITE,TRAPWRITE) {
            AUTHORITY(EPICS_CA)
            PROTOCOL(TLS)
            METHOD(X509)
        }
    }

- ``AUTHORITY(EPICS_CA, "EPICS Root Certificate Authority")`` names the laboratory's certificate
  authority by its common name, which the chart's ``certAuthority.name`` value sets.
- A rule with ``AUTHORITY(EPICS_CA)``, ``PROTOCOL(TLS)``, and ``METHOD(X509)`` matches a
  certificate issued by that authority, or by an authority below it, presented over TLS. A
  ``UAG`` member matches the common name of that certificate.
- The gateway ignores ``READ`` rules: it forwards reads of every PV that ``gateway.pvlist``
  allows. Only the ``WRITE`` rules take effect.
- The rest of the file defines ``CERT_CREATE``, which lets anyone call ``CERT:CREATE``, and
  ``CERT_STATUS`` and ``DEFAULT``, which grant no writes.

Run every step at once
**********************

``kgo_tls`` runs the steps of :ref:`spva_qs_gw_certs` and :ref:`spva_qs_gw_external` in one
command. To run them on a fresh laboratory:

.. code-block:: shell

    kreset_topology simple-with-gateway
    kgo_tls

It requests and approves the certificates inside the laboratory, restarts the IOCs and then the
gateway, copies the trust anchor outside, requests and approves the ``remote`` identity, and reads
through the gateway. When it succeeds, it ends with
``the gateway is open to a holder with a valid certificate``.

Start again or remove the laboratory
************************************

- ``kreset_topology simple-with-gateway`` brings the laboratory back from the images, with a new
  certificate authority and no certificates.
- ``kreset_topology clear`` removes the laboratory and keeps the cluster.
- ``kreset_topology clear --cluster`` removes the cluster as well.

Other laboratories
******************

``example/kubernetes`` holds three more laboratories. Bring one up with
``kreset_topology <topology>``. ``example/kubernetes/README.md`` walks through each.

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Topology
     - What it demonstrates
   * - ``simple``
     - One department, with no gateway: certificates issued, approved, and presented, and access
       rules deciding who may write.
   * - ``federated-shared-root``
     - Two departments under one facility root, each with its own PVACMS, IOCs, and gateway, and
       revocation of a department's authority and of the root itself.
   * - ``federated-non-shared-root``
     - Two departments under two independent roots, with both roots held as trust anchors in
       every keychain.

``example/podman`` runs the same four laboratories in Podman, without a cluster. Its
``helpers.sh`` provides ``build_images``, ``reset_topology``, ``run_in``, ``go_tls``,
``copy_anchor``, and ``lab_status``, which match ``kbuild_images``, ``kreset_topology``,
``krun_in``, ``kgo_tls``, ``kcopy_anchor``, and ``klab_status`` here. See
``example/podman/README.md``.

Troubleshooting
***************

- **Read the gateway's log** with ``kubectl -n spva-lab logs deploy/pvxs-lab-gateway``.
- **A read through the gateway times out after the restarts.** Check that the IOCs serve TLS, then
  restart the gateway again: ``krestart gateway service``.
- **Reads through the gateway work, but writes do not.** Check that the writer holds an identity:
  for a keychain that holds only the trust anchor, ``pvxcert -f`` reports
  ``No identity certificate; trust anchors only:``. Then check that ``readOnly`` is ``false`` in
  ``gateway.conf``, and which group ``gateway.pvlist`` gives the PV.
- **A certificate request reports that no trusted issuer is available.** The pod has no
  ``/etc/epics/issuer`` yet. Run ``kreset_topology simple-with-gateway`` again, and let it finish.
