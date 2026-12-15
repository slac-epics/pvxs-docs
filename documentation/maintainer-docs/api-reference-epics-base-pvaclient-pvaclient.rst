.. _maintainer_api_reference_epics_base_pvaclient_pvaclient:

epics::pvaClient::PvaClient
===========================

``epics::pvaClient::PvaClient`` is a synchronous wrapper for the
callback-based pvAccess client API. ``PvaClient::get()`` returns the single
instance, using the providers you name (``pva ca`` by default); ``channel()``
returns a cached channel, or creates one and waits for it to connect.

.. doxygenclass:: epics::pvaClient::PvaClient
   :project: EPICS_BASE
   :members:
   :no-link:
