.. _maintainer_api_reference_epics_base_pvdata_pvscalar:

epics::pvData::PVScalar
=======================

``epics::pvData::PVScalar`` is the base class of every scalar data field, such
as ``PVDouble`` and ``PVString``. ``getAs<T>()`` and ``putFrom<T>()`` read and
write the value as another scalar type, converting it.

.. doxygenclass:: epics::pvData::PVScalar
   :project: EPICS_BASE
   :members:
   :no-link:
