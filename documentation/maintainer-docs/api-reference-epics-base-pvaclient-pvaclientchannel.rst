.. _maintainer_api_reference_epics_base_pvaclient_pvaclientchannel:

epics::pvaClient::PvaClientChannel
==================================

``epics::pvaClient::PvaClientChannel`` is a channel from ``PvaClient``. It
creates the operation objects (``createGet()``, ``createPut()``,
``createPutGet()``, ``createMonitor()``, ``createProcess()``,
``createRPC()``); ``get()`` and ``put()`` reuse a cached one, and shortcuts
such as ``getDouble()`` and ``putDouble()`` read or write the ``value`` field
in one call.

.. doxygenclass:: epics::pvaClient::PvaClientChannel
   :project: EPICS_BASE
   :members:
   :no-link:
