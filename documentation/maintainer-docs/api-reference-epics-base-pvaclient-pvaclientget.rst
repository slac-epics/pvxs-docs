.. _maintainer_api_reference_epics_base_pvaclient_pvaclientget:

epics::pvaClient::PvaClientGet
==============================

``epics::pvaClient::PvaClientGet`` is a synchronous alternative to
``ChannelGet``. ``get()`` issues a get and waits for it, throwing
``std::runtime_error`` on failure; ``issueGet()`` and ``waitGet()`` split the
two steps, and ``getData()`` returns the result.

.. doxygenclass:: epics::pvaClient::PvaClientGet
   :project: EPICS_BASE
   :members:
   :no-link:
