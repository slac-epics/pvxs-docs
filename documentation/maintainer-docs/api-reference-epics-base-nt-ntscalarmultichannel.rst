.. _maintainer_api_reference_epics_base_nt_ntscalarmultichannel:

epics::nt::NTScalarMultiChannel
===============================

``epics::nt::NTScalarMultiChannel`` wraps a ``PVStructure`` of type
``epics:nt/NTScalarMultiChannel:1.0``, which has the fields of
``NTMultiChannel`` except that ``value`` is a scalar array of one type,
``double`` unless the builder sets another.

.. doxygenclass:: epics::nt::NTScalarMultiChannel
   :project: EPICS_BASE
   :members:
   :no-link:
