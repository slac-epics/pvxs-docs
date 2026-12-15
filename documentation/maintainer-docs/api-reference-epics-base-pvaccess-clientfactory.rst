.. _maintainer_api_reference_epics_base_pvaccess_clientfactory:

epics::pvAccess::ClientFactory
==============================

``epics::pvAccess::ClientFactory`` has two static functions, ``start()`` and
``stop()``, and both do nothing. The ``pva`` client provider registers itself
the first time ``ChannelProviderRegistry::clients()`` is called.

.. doxygenclass:: epics::pvAccess::ClientFactory
   :project: EPICS_BASE
   :members:
   :no-link:
