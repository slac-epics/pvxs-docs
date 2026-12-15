.. _programmers_applications:

Writing IOCs, Servers, and Clients
====================================

This page is a practical cookbook for the most common tasks when writing
EPICS applications and services using pvxs (C++), P4P (Python), or Phoebus
``core-pva`` (Java).

Secure PVAccess does not require a different programming interface for
ordinary get, put, monitor, and RPC operations. You write a client or
server in the normal way, then enable secure transport by providing
keychains and TLS configuration through the process environment or the
language binding's configuration objects (see :doc:`configuration`).

The keychain variables ``EPICS_PVA_TLS_KEYCHAIN`` and
``EPICS_PVAS_TLS_KEYCHAIN`` work in all three implementations. Each takes a
file path, optionally followed by ``;`` and the keychain password. pvxs and
P4P also read ``EPICS_PVA_TLS_OPTIONS`` and ``EPICS_PVAS_TLS_OPTIONS``;
Phoebus reads only ``client_cert=require`` from ``EPICS_PVAS_TLS_OPTIONS``.
A PKCS#12 keychain file produced by any of the ``authnxxx`` certificate
tools works unchanged with C++, Python, and Java clients.  For a map of
all available tools and a step-by-step guide to standing up PVACMS and
obtaining certificates, see :doc:`tools` before reading this cookbook.

----

Simple GET
----------

Read the current value of a PV once and return.  The call blocks until the
server replies or the timeout expires.

**C++**

.. code-block:: c++

   #include <iostream>
   #include <pvxs/client.h>
   #include <pvxs/log.h>

   int main() {
       pvxs::logger_config_env();
       auto ctxt = pvxs::client::Context::fromEnv();
       try {
           auto val = ctxt.get("MY:PV").exec()->wait(5.0);
           std::cout << val << "\n";
       } catch (const std::exception& e) {
           std::cerr << "GET failed: " << e.what() << "\n";
           return 1;
       }
   }

**Python (P4P)**

.. code-block:: python

   from p4p.client.thread import Context, RemoteError, TimeoutError

   with Context('pva') as ctxt:
       try:
           val = ctxt.get('MY:PV', timeout=5.0)
           print(val)
       except RemoteError as e:
           print('Server error:', e)
       except TimeoutError:
           print('Timed out')

**Java (Phoebus core-pva)**

.. code-block:: java

   import org.epics.pva.client.*;
   import java.util.concurrent.TimeUnit;

   try (PVAClient client = new PVAClient()) {
       PVAChannel ch = client.getChannel("MY:PV");
       ch.connect().get(5, TimeUnit.SECONDS);
       System.out.println(ch.read("").get(5, TimeUnit.SECONDS));
   }

----

Simple PUT
----------

Write a new value to a PV.  These examples write the ``value`` field; the
C++ and Java calls take the path of the field to write.

**C++**

.. code-block:: c++

   #include <iostream>
   #include <pvxs/client.h>

   auto ctxt = pvxs::client::Context::fromEnv();
   try {
       ctxt.put("MY:PV")
           .set("value", 3.14)
           .exec()
           ->wait(5.0);
   } catch (const pvxs::client::RemoteError& e) {
       // Server rejected the PUT (for example, access denied)
       std::cerr << "PUT rejected: " << e.what() << "\n";
   }

**Python (P4P)**

.. code-block:: python

   from p4p.client.thread import Context, RemoteError

   with Context('pva') as ctxt:
       try:
           ctxt.put('MY:PV', 3.14)
       except RemoteError as e:
           print('PUT rejected by server:', e)

**Java (Phoebus core-pva)**

.. code-block:: java

   import org.epics.pva.client.*;
   import java.util.concurrent.TimeUnit;

   try (PVAClient client = new PVAClient()) {
       PVAChannel ch = client.getChannel("MY:PV");
       ch.connect().get(5, TimeUnit.SECONDS);
       ch.write(false, "value", 3.14).get(5, TimeUnit.SECONDS);
   }

----

Monitoring a PV
---------------

Subscribe to value changes.

**C++**

pvxs calls the ``event`` callback when the subscription's queue goes from
empty to not empty. Call ``pop()`` until it returns an empty ``Value``:
until then, no further callback arrives. A disconnect queues a
``Disconnect``, and the subscription resumes when the channel reconnects.
``Finished`` means the server ended the subscription; it derives from
``Disconnect``, so catch it first.

.. code-block:: c++

   #include <atomic>
   #include <csignal>
   #include <iostream>
   #include <epicsThread.h>
   #include <pvxs/client.h>
   #include <pvxs/log.h>

   static std::atomic<bool> running{true};

   int main() {
       pvxs::logger_config_env();
       auto ctxt = pvxs::client::Context::fromEnv();

       auto sub = ctxt.monitor("MY:PV")
           .event([](pvxs::client::Subscription& s) {
               while (true) {
                   try {
                       auto val = s.pop();
                       if (!val)
                           break;  // queue empty
                       std::cout << "Update: " << val << "\n";
                   } catch (const pvxs::client::Finished&) {
                       running = false;
                   } catch (const pvxs::client::Disconnect&) {
                       std::cout << "Disconnected\n";
                   } catch (const std::exception& e) {
                       std::cerr << "Error: " << e.what() << "\n";
                   }
               }
           })
           .exec();

       std::signal(SIGINT, [](int) { running = false; });
       while (running)
           epicsThreadSleep(0.1);
   }

**Python (P4P)**

Pass ``notify_disconnect=True`` to receive ``Disconnected`` and
``RemoteError`` in the same callback as normal value updates:

.. code-block:: python

   import time, signal
   from p4p.client.thread import Context, Disconnected, RemoteError

   running = True
   signal.signal(signal.SIGINT, lambda *a: globals().__setitem__('running', False))

   with Context('pva') as ctxt:
       def on_update(v):
           if isinstance(v, Disconnected):
               print('Disconnected')
           elif isinstance(v, RemoteError):
               print('Server error:', v)
           else:
               print('Update:', v)

       sub = ctxt.monitor('MY:PV', on_update, notify_disconnect=True)
       while running:
           time.sleep(0.1)
       sub.close()

Without ``notify_disconnect=True``, your callback receives only value
updates: P4P drops ``Disconnected`` and logs ``RemoteError``.

**Java (Phoebus core-pva)**

``MonitorListener`` receives ``null`` for all three parameters when the
server ends the subscription normally:

.. code-block:: java

   import org.epics.pva.client.*;
   import java.util.concurrent.CountDownLatch;
   import java.util.concurrent.TimeUnit;

   try (PVAClient client = new PVAClient()) {
       CountDownLatch done = new CountDownLatch(1);
       PVAChannel ch = client.getChannel("MY:PV",
           (channel, state) -> {
               System.out.println("State: " + state);
               if (state == ClientChannelState.CLOSED)
                   done.countDown();
           });

       ch.connect().get(5, TimeUnit.SECONDS);
       ch.subscribe("", (channel, changes, overruns, data) -> {
           if (data == null) {
               System.out.println("Subscription ended");
               done.countDown();
           } else {
               System.out.println(channel.getName() + " = " + data);
           }
       });
       done.await();
   }

----

Error handling
--------------

Common failure modes and how to handle them in each language.

**C++: RemoteError and Timeout**

By default, an operation interrupted by a disconnect is reissued after the
channel reconnects. If no reply arrives in time, ``wait()`` throws
``Timeout``.

.. code-block:: c++

   #include <iostream>
   #include <pvxs/client.h>

   auto ctxt = pvxs::client::Context::fromEnv();

   try {
       auto val = ctxt.get("MY:PV").exec()->wait(5.0);
   }
   catch (const pvxs::client::RemoteError& e) {
       // Server explicitly rejected the request
       std::cerr << "Server error: " << e.what() << "\n";
   }
   catch (const pvxs::client::Timeout& e) {
       // No reply within 5 seconds
       std::cerr << "Timed out: " << e.what() << "\n";
   }
   catch (const std::exception& e) {
       // Other local failure
       std::cerr << "Failed: " << e.what() << "\n";
   }

In a PUT handler on the server side, call ``op->error()`` to send the error
string back to the client as a ``RemoteError``:

.. code-block:: c++

   pv.onPut([](pvxs::server::SharedPV& pv,
               std::unique_ptr<pvxs::server::ExecOp>&& op,
               pvxs::Value&& val) {
       if (val["value"].as<double>() < 0.0) {
           op->error("Value must be non-negative");
           return;
       }
       pv.post(val);
       op->reply();
   });

**Python (P4P)**

.. code-block:: python

   from p4p.client.thread import Context, RemoteError, TimeoutError, Disconnected

   with Context('pva') as ctxt:
       # GET with throw=True (default): raises on error
       try:
           v = ctxt.get('MY:PV')
       except RemoteError as e:
           print('server said:', e)
       except TimeoutError:
           print('timed out')

       # GET with throw=False: returns the Exception object instead of raising
       result = ctxt.get('MY:PV', throw=False)
       if isinstance(result, Exception):
           print('error:', result)

       # PUT: same pattern
       err = ctxt.put('MY:PV', 99.0, throw=False)
       if isinstance(err, Exception):
           print('PUT failed:', err)

**Java (Phoebus core-pva)**

.. code-block:: java

   import org.epics.pva.client.*;
   import java.util.concurrent.*;

   try (PVAClient client = new PVAClient()) {
       PVAChannel ch = client.getChannel("MY:PV");
       ch.connect().get(5, TimeUnit.SECONDS);

       try {
           ch.read("").get(5, TimeUnit.SECONDS);
       } catch (ExecutionException e) {
           // Unwrap: e.getCause() is the actual server error
           System.err.println("Server error: " + e.getCause().getMessage());
       } catch (TimeoutException e) {
           System.err.println("Timed out");
       }
   }

----

Server: hard-coded inline permission checks
-------------------------------------------

The simplest way to enforce access policy is to inspect the client's
credentials directly in the PUT or RPC handler and call ``op->error()``
to reject the request.  This approach is fast and requires no external
configuration, but the policy is compiled into the executable.  To
express policy in a configuration file that you can change without
recompiling, use asLib with an ACF file, as the
`Using asLib for ACF-based access control`_ section shows.

A server-side PUT handler receives the client's credentials on every
operation.  Check ``credentials()->isTLS``, ``method``, ``account``,
``subject``, or ``roles()`` to enforce policy before applying the write.
For a certificate, ``account`` is the common name and ``subject`` the
certificate subject in the form ``CN=alice,OU=staff,O=acme,C=US``.

**C++**

.. code-block:: c++

   #include <pvxs/server.h>
   #include <pvxs/sharedpv.h>
   #include <pvxs/nt.h>

   auto pv = pvxs::server::SharedPV::buildMailbox();
   pv.open(pvxs::nt::NTScalar{pvxs::TypeCode::Float64}.create());

   pv.onPut([](pvxs::server::SharedPV& pv,
               std::unique_ptr<pvxs::server::ExecOp>&& op,
               pvxs::Value&& val) {
       const auto& cred = *op->credentials();

       // Require TLS with a named account
       if (!cred.isTLS || cred.method != "x509") {
           op->error("TLS client certificate required");
           return;
       }
       // Check group membership
       auto roles = cred.roles();
       if (roles.find("operators") == roles.end()) {
           op->error("Not in 'operators' group");
           return;
       }
       pv.post(val);
       op->reply();
   });

   pvxs::server::Server::fromEnv()
       .addPV("MY:PV", pv)
       .run();

**Python (P4P)**

.. code-block:: python

   from p4p.nt import NTScalar
   from p4p.server import Server
   from p4p.server.thread import SharedPV

   pv = SharedPV(nt=NTScalar('d'), initial=0.0)

   @pv.put
   def handle(pv, op):
       # op.account() is "x509/<CN>" for a certificate, the user name
       # for "ca", or "anonymous/anonymous"
       # op.roles() is the set of group memberships
       if 'operators' not in op.roles():
           op.done(error='Not in operators group')
           return
       pv.post(op.value())
       op.done()

   Server.forever(providers=[{'MY:PV': pv}])

**Java (Phoebus core-pva)**

Override ``ServerAuthorization.hasWriteAccess()`` to control write access
globally, or check inside the write event handler. The default
``ServerAuthorization`` refuses writes from anonymous clients.

.. code-block:: java

   import org.epics.pva.common.PVAAuth;
   import org.epics.pva.data.*;
   import org.epics.pva.server.*;

   try (PVAServer server = new PVAServer()) {
       server.configureAuthorization(new ServerAuthorization() {
           @Override
           public boolean hasWriteAccess(String pv_name,
                                         ClientAuthentication auth) {
               // Require x509 (TLS with client certificate)
               return auth.getType() == PVAAuth.x509;
           }
       });

       PVAStructure data = new PVAStructure("demo", "demo_t",
                                            new PVADouble("value", 0.0));
       server.createPV("MY:PV", data.cloneData(),
           (tcp, pv, changes, written) -> pv.update(written));

       Thread.sleep(Long.MAX_VALUE);
   }

----

.. _using_aslib_acf:

Using asLib for ACF-based access control
-----------------------------------------

asLib is not limited to IOC processes.  Any standalone pvxs server can
load an ACF file and evaluate it for each request, so you change the
access policy by editing the ACF file, without recompiling.  This is how
PVACMS controls administrative access to its certificate-management PVs.

.. seealso::

   :ref:`acf_implementation_coverage`: which implementations support the
   ``METHOD``, ``AUTHORITY``, and ``PROTOCOL`` ACF predicates.

Standalone server (no IOC)
~~~~~~~~~~~~~~~~~~~~~~~~~~~

The pattern used by PVACMS:

1. **Call** ``asInitFile()`` **at startup**, before creating the pvxs
   server or registering any PVs.  The ACF file path comes from a
   configuration file, environment variable, or command-line flag.

2. **Create one** ``ASMEMBERPVT`` **per access group** (usually just
   ``"DEFAULT"``) using ``asAddMember()``, typically as a ``static``
   local inside the handler lambda so it is created on first call and
   lives for the process lifetime.

3. **Per request, on the handler stack**, map the operation's
   credentials (``op->credentials()``) to an asLib identity with
   ``asAddClientIdentity()``, then call ``asCheckPut()`` to test write
   permission.  Release the client handle with ``asRemoveClient()`` on
   every exit from the handler, with a scope guard.

.. note::

   This pattern uses only the access-security functions from epics-base
   (``asLib.h`` in ``Com``, plus ``dbBase.h`` for the ``ASL1`` level
   constant); it does not require the pvxsIoc library or ``iocInit()``.

.. code-block:: c++

   #include <memory>
   #include <stdexcept>
   #include <string>
   #include <asLib.h>
   #include <dbBase.h>
   #include <pvxs/server.h>
   #include <pvxs/sharedpv.h>
   #include <pvxs/nt.h>

   // --- At process startup, before building the server: ---

   if (asInitFile("/etc/myapp/myapp.acf", "")) {
       throw std::runtime_error("Failed to load ACF file");
   }

   // --- In the PUT handler: ---

   auto pv = pvxs::server::SharedPV::buildMailbox();
   pv.open(pvxs::nt::NTScalar{pvxs::TypeCode::Float64}.create());

   pv.onPut([](pvxs::server::SharedPV& pv,
               std::unique_ptr<pvxs::server::ExecOp>&& op,
               pvxs::Value&& val) {

       // Register the ASG member once (static: lives for the process lifetime).
       static ASMEMBERPVT as_member = []() {
           ASMEMBERPVT m{};
           if (asAddMember(&m, "DEFAULT"))
               throw std::runtime_error("asAddMember failed");
           return m;
       }();

       // Per request: map pvxs credentials to an asLib identity and check.
       const auto& cred = *op->credentials();

       // asLib wants the peer host without the port; cred.peer is
       // "address:port", so strip the trailing ":port" (the last colon,
       // which leaves bracketed IPv6 literals like "[::1]" intact).
       std::string host = cred.peer;
       const auto colon = host.find_last_of(':');
       if (colon != std::string::npos)
           host.resize(colon);

       ASIDENTITY id{};
       id.user      = cred.account.c_str();
       id.host      = const_cast<char*>(host.c_str());
       id.method    = cred.method.c_str();
       id.authority = cred.authority.c_str();
       id.protocol  = cred.isTLS ? AS_PROTOCOL_TLS : AS_PROTOCOL_TCP;

       // RAII: tie the asLib client handle to the enclosing scope so
       // asRemoveClient() runs on every exit path (including exceptions).
       ASCLIENTPVT client{};
       asAddClientIdentity(&client, as_member, ASL1, id);
       std::unique_ptr<void, void(*)(void*)> client_guard(
           &client, [](void* c) { asRemoveClient(static_cast<ASCLIENTPVT*>(c)); });

       if (!asCheckPut(client)) {
           op->error("access denied");
           return;
       }

       pv.post(val);
       op->reply();
   });

   pvxs::server::Server::fromEnv().addPV("MY:PV", pv).run();

``asAddClientIdentity()`` registers the client's identity with asLib,
``asCheckPut()`` tests write permission, and ``asRemoveClient()`` releases
the client handle.

The example checks the account identity only.  To let a ``UAG`` name an
operating system group, also add a client for each group in
``cred.roles()`` as the identity ``role/<group>``, and allow the write if
any of the clients may write, as PVACMS does.

The following minimal ACF lets the administrators in ``ADMINS`` write
when they connect over TLS with a certificate, and lets everyone read. The
example adds its clients at level ``ASL1``, and only ``RULE(1, ...)`` rules
apply at that level:

.. code-block:: text

   UAG(ADMINS) {alice, bob}

   ASG(DEFAULT) {
       RULE(1, READ)
       RULE(1, WRITE) {
           UAG(ADMINS)
           METHOD("x509")
           PROTOCOL("tls")
       }
   }

To apply an edited ACF file without restarting, call ``asInitFile()``
again. It moves each ``ASMEMBERPVT`` into the group of the same name in
the new file (or ``DEFAULT`` if the file has none), recomputes the access
of the clients attached to it, and frees the old configuration. If the
new file does not parse, ``asInitFile()`` returns an error and the
previous configuration stays in force.

In an IOC (pvxsIoc)
~~~~~~~~~~~~~~~~~~~~

Inside an IOC, ``iocInit`` loads the ACF file named by ``asSetFilename``,
and pvxsIoc checks each PUT itself, against every identity of the client:
the account, ``role/<group>`` for each group the account belongs to and,
with epics-base-tls, the certificate subject when it names more than the
common name. The PUT proceeds if any of them may write; otherwise the
client receives the error ``Put not permitted``. Record and device support
need no access-security code.

When pvxsIoc is compiled against epics-base with
``EPICS_ASLIB_HAS_IDENTITY`` defined, as epics-base-tls defines it,
pvxsIoc passes asLib the method (``x509``, ``ca`` or ``anonymous``), the
authority and the protocol (``AS_PROTOCOL_TLS`` or ``AS_PROTOCOL_TCP``)
with each identity, so ACF rules can use ``METHOD``, ``AUTHORITY`` and
``PROTOCOL``.

Without ``EPICS_ASLIB_HAS_IDENTITY``, pvxsIoc passes a certificate
identity to ``asAddClient()`` as the user name ``x509/<CN>``, with no
method, authority or protocol.

----

Accepting only TLS connections
------------------------------

Set ``EPICS_PVAS_SERVER_PORT=NO`` (``FALSE``, ``OFF`` and ``DISABLED`` also
work) to stop a pvxs server from opening its plaintext listener, so that it
accepts only TLS connections. Standalone pvxs servers, IOCs, and P4P
servers all read this setting:

.. code-block:: shell

   export EPICS_PVAS_SERVER_PORT=NO
   export EPICS_PVAS_TLS_OPTIONS="client_cert=require"

``client_cert=require`` makes every TLS client present a certificate.
Without it, a server with no plaintext listener logs a warning at startup
that anonymous TLS clients are still accepted. If TLS is also disabled, or
pvxs was built without OpenSSL, creating the server fails with ``TCP
disabled with TLS disabled or unavailable: no transport left to serve``.
If the server has no keychain, it starts but logs that it is unreachable.

To keep the plaintext listener but refuse particular operations, check
``credentials()->isTLS`` where each operation arrives.

For a **SharedPV**, check in the PUT handler:

**C++**

.. code-block:: c++

   #include <pvxs/server.h>
   #include <pvxs/sharedpv.h>
   #include <pvxs/nt.h>

   auto pv = pvxs::server::SharedPV::buildMailbox();
   pv.open(pvxs::nt::NTScalar{pvxs::TypeCode::Float64}.create());

   // Reject any PUT that did not arrive over TLS
   pv.onPut([](pvxs::server::SharedPV& pv,
               std::unique_ptr<pvxs::server::ExecOp>&& op,
               pvxs::Value&& val) {
       if (!op->credentials()->isTLS) {
           op->error("TLS required: plain TCP connections not accepted");
           return;
       }
       pv.post(val);
       op->reply();
   });

For a custom ``Source``, check in ``onCreate()`` to refuse the channel
before any operation:

.. code-block:: c++

   #include <cstring>
   #include <memory>
   #include <pvxs/nt.h>
   #include <pvxs/server.h>
   #include <pvxs/source.h>

   // Serves MY:PV, read-only, to TLS clients only.
   struct TlsOnlySource : public pvxs::server::Source {
       pvxs::Value value = pvxs::nt::NTScalar{pvxs::TypeCode::Float64}.create();

       void onSearch(Search& search) override {
           for (auto& name : search) {
               if (std::strcmp(name.name(), "MY:PV") == 0)
                   name.claim();
           }
       }

       void onCreate(std::unique_ptr<pvxs::server::ChannelControl>&& chan) override {
           if (chan->name() != "MY:PV")
               return;            // not this Source's PV
           if (!chan->credentials()->isTLS) {
               chan->close();     // refuse the channel before any operation
               return;
           }
           auto value = this->value;
           chan->onOp([value](std::unique_ptr<pvxs::server::ConnectOp>&& op) {
               op->onGet([value](std::unique_ptr<pvxs::server::ExecOp>&& get) {
                   get->reply(value);
               });
               op->connect(value);
           });
       }
   };

   pvxs::server::Server::fromEnv()
       .addSource("tlsonly", std::make_shared<TlsOnlySource>())
       .run();

**Python (P4P)**

P4P does not expose ``isTLS`` to Python-level handlers.  Check the
authentication method instead: ``x509`` authentication is only possible
over TLS, and ``op.account()`` starts with ``x509/`` only for it.

.. code-block:: python

   @pv.put
   def handle(pv, op):
       if not op.account().startswith('x509/'):
           op.done(error='TLS client certificate required')
           return
       pv.post(op.value())
       op.done()

**Java (Phoebus core-pva)**

``hasWriteAccess`` receives the ``ClientAuthentication``, which includes the
authentication type.  ``x509`` implies TLS; ``anonymous`` and ``ca`` may be
either:

.. code-block:: java

   server.configureAuthorization(new ServerAuthorization() {
       @Override
       public boolean hasWriteAccess(String pv_name, ClientAuthentication auth) {
           // Allow writes only from clients that presented a certificate
           return auth.getType() == PVAAuth.x509;
       }
   });

----

Runtime reconfiguration (C++)
------------------------------

To reload the TLS configuration (for example after a new keychain file has
been installed), call ``reconfigure()``.

* On a server, ``reconfigure()`` stops the server, drops all connections,
  rebuilds it with the given configuration, and restarts it if it was
  running.
* On a client, it reloads TLS only, and only when the given configuration
  names a keychain. If the new certificate is usable, the client drops its
  connections and reconnects with it.

In an IOC, the ``pvxreconfigure`` shell command reconfigures the IOC's
server from the current ``EPICS_PVA*`` environment variables.

.. code-block:: c++

   #include <pvxs/client.h>
   #include <pvxs/server.h>

   // Server
   auto serv = pvxs::server::Server::fromEnv().start();
   // ...
   serv.reconfigure(serv.config());

   // Client
   auto cli_conf = pvxs::client::Config::fromEnv();
   auto cli = cli_conf.build();
   // ...
   cli.reconfigure(cli_conf);

----

Access rights change notifications (Java client)
-------------------------------------------------

The PVAccess protocol defines a ``CMD_ACL_CHANGE`` message that tells a
client whether it may write a channel. The Phoebus Java server sends it
when a channel is created, when ``ServerPV.setWritable()`` changes the
PV's write support, and when a status update arrives for the client's
certificate. Phoebus uses it to show its read-only indicator without first
attempting a PUT.

pvxs servers, which include IOCs and P4P servers, never send
``CMD_ACL_CHANGE``. Against them the listener is never called and
``isWritable()`` stays ``true``; a refused write fails when you attempt it.

The Phoebus ``core-pva`` Java client receives these notifications via a
``ClientAccessRightsListener`` registered at channel creation:

.. code-block:: java

   import org.epics.pva.client.*;
   import java.util.concurrent.TimeUnit;

   try (PVAClient client = new PVAClient()) {
       PVAChannel ch = client.getChannel(
           "MY:PV",
           (channel, state) -> System.out.println("State: " + state),
           (channel, isWritable) -> System.out.println("Writable: " + isWritable));

       ch.connect().get(5, TimeUnit.SECONDS);
       System.out.println("Writable: " + ch.isWritable());
   }

----

IOC applications (C++ only)
----------------------------

An IOC uses the same Secure PVAccess runtime configuration as a standalone
server, but the process is linked with ``pvxsIoc`` and loads ``pvxsIoc.dbd``.
IOC processes are C++ only; P4P and Phoebus do not implement the EPICS
IOC shell or record layer.

Building an IOC
~~~~~~~~~~~~~~~

Add ``pvxsIoc`` and ``pvxs`` to your IOC Makefile, add ``pvxsIoc.dbd`` to
the IOC's database definition file, and install that file with
``DBD +=``:

.. code-block:: make

   # iocApp/src/Makefile
   PROD_IOC += myioc
   DBD += myioc.dbd
   myioc_SRCS += myioc_registerRecordDeviceDriver.cpp
   myioc_SRCS_DEFAULT += myiocMain.cpp

   myioc_DBD += base.dbd
   myioc_DBD += pvxsIoc.dbd

   myioc_LIBS += pvxsIoc pvxs
   myioc_LIBS += $(EPICS_BASE_IOC_LIBS)

In ``configure/RELEASE.local``, with ``EPICS_BASE`` last:

.. code-block:: make

   PVXS       = /path/to/pvxs
   EPICS_BASE = /path/to/epics-base

The minimal IOC main runs the startup script and then an interactive IOC
shell:

.. code-block:: c++

   // iocApp/src/myiocMain.cpp
   #include <epicsExit.h>
   #include <epicsThread.h>
   #include <iocsh.h>

   int main(int argc, char *argv[]) {
       if (argc >= 2) {
           iocsh(argv[1]);
           epicsThreadSleep(.2);
       }
       iocsh(NULL);
       epicsExit(0);
       return 0;
   }

Startup script
~~~~~~~~~~~~~~

pvxsIoc creates its server from the environment when
``myioc_registerRecordDeviceDriver`` runs, so set the ``EPICS_PVA*``
variables before that line:

.. code-block:: shell

   #!../../bin/linux-x86_64/myioc
   ## iocBoot/iocmyioc/st.cmd

   < envPaths

   epicsEnvSet("EPICS_PVAS_TLS_KEYCHAIN", "/ioc/private/server.p12")
   epicsEnvSet("EPICS_PVAS_TLS_OPTIONS",  "client_cert=require")
   epicsEnvSet("EPICS_PVA_ADDR_LIST",     "pvacms-host")
   epicsEnvSet("EPICS_PVA_AUTO_ADDR_LIST","NO")

   cd "${TOP}"
   dbLoadDatabase "dbd/myioc.dbd"
   myioc_registerRecordDeviceDriver pdbbase

   dbLoadRecords "db/myrecs.db", "P=MYIOC:"

   iocInit

----

RPC and management PVs
----------------------

pvxs servers can expose management actions as RPC process variables using
``SharedPV::onRPC()``.  PVACMS serves certificate creation
(``CERT:CREATE``) and certificate listing (``CERT:LIST``) as RPC PVs;
approval, denial, and revocation are PUTs to a certificate's status PV.
Application services that need management endpoints should follow this
model:

* publish normal data through ``SharedPV`` or a custom ``Source``;
* publish administrative actions as RPC process variables;
* protect those actions with ACF rules or inline credential checks as
  shown in :doc:`spva-authorization`.

.. code-block:: c++

   #include <string>
   #include <pvxs/nt.h>
   #include <pvxs/server.h>
   #include <pvxs/sharedpv.h>

   auto rpc_pv = pvxs::server::SharedPV::buildReadonly();

   // RPC PVs can be called even before open()
   rpc_pv.onRPC([](pvxs::server::SharedPV&,
                   std::unique_ptr<pvxs::server::ExecOp>&& op,
                   pvxs::Value&& args) {
       const auto& cred = *op->credentials();
       if (!cred.isTLS || cred.method != "x509") {
           op->error("Admin RPC requires TLS client certificate");
           return;
       }
       // ... handle the RPC ...
       auto result = pvxs::nt::NTScalar{pvxs::TypeCode::String}.create();
       result["value"] = std::string("ok");
       op->reply(result);
   });

   pvxs::server::Server::fromEnv()
       .addPV("MY:ADMIN:RPC", rpc_pv)
       .run();

----

Server applications: full lifecycle
-----------------------------------

**C++**

.. code-block:: c++

   #include <iostream>
   #include <pvxs/nt.h>
   #include <pvxs/server.h>
   #include <pvxs/sharedpv.h>
   #include <pvxs/log.h>

   int main() {
       pvxs::logger_config_env();

       auto initial = pvxs::nt::NTScalar{pvxs::TypeCode::Float64}.create();
       initial["value"] = 42.0;

       auto pv = pvxs::server::SharedPV::buildMailbox();
       pv.open(initial);

       pv.onFirstConnect([](pvxs::server::SharedPV&) {
           std::cout << "First client connected\n";
       });
       pv.onLastDisconnect([](pvxs::server::SharedPV&) {
           std::cout << "Last client disconnected\n";
       });

       pvxs::server::Server::fromEnv()
           .addPV("MY:PV", pv)
           .run();
       return 0;
   }

For secure operation, the server uses
``${XDG_CONFIG_HOME}/pva/1.5/server.p12`` if that file exists. To use
another keychain, set ``EPICS_PVAS_TLS_KEYCHAIN``:

.. code-block:: shell

   export EPICS_PVAS_TLS_KEYCHAIN=/path/to/server.p12
   export EPICS_PVAS_TLS_OPTIONS="client_cert=require"

**Python (P4P)**

.. code-block:: python

   from p4p.nt import NTScalar
   from p4p.server import Server
   from p4p.server.thread import SharedPV

   pv = SharedPV(nt=NTScalar('d'), initial=0.0)

   @pv.put
   def handle(pv, op):
       pv.post(op.value())
       op.done()

   # TLS from environment: EPICS_PVAS_TLS_KEYCHAIN=/path/to/server.p12
   Server.forever(providers=[{'MY:PV': pv}])

To configure TLS programmatically:

.. code-block:: python

   with Server(providers=[{'MY:PV': pv}], conf={
       'EPICS_PVAS_TLS_KEYCHAIN': '/path/to/server.p12',
       'EPICS_PVAS_TLS_OPTIONS': 'client_cert=require',
   }) as srv:
       import time; time.sleep(3600)

**Java (Phoebus core-pva)**

.. code-block:: java

   import org.epics.pva.data.*;
   import org.epics.pva.server.*;

   // TLS from environment: EPICS_PVAS_TLS_KEYCHAIN=/path/to/server.p12
   try (PVAServer server = new PVAServer()) {
       PVAStructure data = new PVAStructure("demo", "demo_t",
                                            new PVADouble("value", 42.0));
       ServerPV pv = server.createPV("MY:PV", data.cloneData(),
           (tcp, p, changes, written) -> p.update(written));

       Thread.sleep(Long.MAX_VALUE);
   }
