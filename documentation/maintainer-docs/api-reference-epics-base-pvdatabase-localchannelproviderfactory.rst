.. _maintainer_api_reference_epics_base_pvdatabase_localchannelproviderfactory:

epics::pvDatabase::LocalChannelProviderFactory
==============================================

``epics::pvDatabase::LocalChannelProviderFactory``, defined in
``channelProviderLocal.cpp``, is the ``ChannelProviderFactory`` that
``getChannelProviderLocal()`` registers under the name ``local``.
``sharedInstance()`` creates the single ``ChannelProviderLocal`` on first use;
``newInstance()`` throws ``std::logic_error``.

.. doxygenclass:: epics::pvDatabase::LocalChannelProviderFactory
   :project: EPICS_BASE
   :members:
   :no-link:
