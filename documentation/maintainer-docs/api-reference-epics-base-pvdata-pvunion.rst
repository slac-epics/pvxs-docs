.. _maintainer_api_reference_epics_base_pvdata_pvunion:

epics::pvData::PVUnion
======================

``epics::pvData::PVUnion`` is the data of a union field: one subfield whose
type the ``Union`` allows. ``select()`` chooses the subfield by index or name
and returns it, ``get()`` returns the selected subfield, and ``set()`` stores
a field you supply.

.. doxygenclass:: epics::pvData::PVUnion
   :project: EPICS_BASE
   :members:
   :no-link:
