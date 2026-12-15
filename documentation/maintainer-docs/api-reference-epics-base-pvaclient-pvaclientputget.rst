.. _maintainer_api_reference_epics_base_pvaclient_pvaclientputget:

epics::pvaClient::PvaClientPutGet
=================================

``epics::pvaClient::PvaClientPutGet`` is a synchronous alternative to
``ChannelPutGet``. ``putGet()``, ``getPut()`` and ``getGet()`` issue the
request and wait for it; ``getPutData()`` and ``getGetData()`` return the put
and get data.

.. doxygenclass:: epics::pvaClient::PvaClientPutGet
   :project: EPICS_BASE
   :members:
   :no-link:
