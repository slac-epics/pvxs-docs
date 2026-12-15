.. _maintainer_api_reference_epics_base_pvdata_pvstructure:

epics::pvData::PVStructure
==========================

``epics::pvData::PVStructure`` is the data of a structure whose type is a
``Structure``. ``getSubField()`` returns a named subfield, or null if there is
none or, in its template form, if it has another type; ``getSubFieldT()``
throws ``std::runtime_error`` instead.

.. doxygenclass:: epics::pvData::PVStructure
   :project: EPICS_BASE
   :members:
   :no-link:
