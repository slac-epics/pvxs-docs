.. _maintainer_api_reference_epics_base_nt_ntmultichannel:

epics::nt::NTMultiChannel
=========================

``epics::nt::NTMultiChannel`` wraps a ``PVStructure`` of type
``epics:nt/NTMultiChannel:1.0``: the values of several channels as a union
array ``value`` and their names in ``channelName``, with optional per-channel
arrays (``severity``, ``status``, ``message``, ``secondsPastEpoch``,
``nanoseconds``, ``userTag``, ``isConnected``) and optional ``descriptor``,
``alarm`` and ``timeStamp`` fields.

.. doxygenclass:: epics::nt::NTMultiChannel
   :project: EPICS_BASE
   :members:
   :no-link:
