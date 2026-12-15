.. _maintainer_api_reference_epics_base_pvaclient_pvaclientmultichannel:

epics::pvaClient::PvaClientMultiChannel
=======================================

``epics::pvaClient::PvaClientMultiChannel`` is a synchronous interface to
several channels at once. ``create()`` takes the channel names, ``connect()``
connects them all, and ``createGet()``, ``createPut()``, ``createMonitor()``,
``createNTGet()``, ``createNTPut()`` and ``createNTMonitor()`` create
operations across all of them.

.. doxygenclass:: epics::pvaClient::PvaClientMultiChannel
   :project: EPICS_BASE
   :members:
   :no-link:
