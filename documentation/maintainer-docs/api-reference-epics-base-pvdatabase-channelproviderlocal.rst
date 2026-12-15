.. _maintainer_api_reference_epics_base_pvdatabase_channelproviderlocal:

epics::pvDatabase::ChannelProviderLocal
=======================================

``epics::pvDatabase::ChannelProviderLocal`` is the ``local`` channel provider,
which gives pvAccess access to the records of the master ``PVDatabase``; a
record name is a channel name. ``getChannelProviderLocal()`` returns it,
registering it with the server provider registry on first use.

.. doxygenclass:: epics::pvDatabase::ChannelProviderLocal
   :project: EPICS_BASE
   :members:
   :no-link:
