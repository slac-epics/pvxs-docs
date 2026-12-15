.. _maintainer_api_reference_epics_base_pvdata_field:

epics::pvData::Field
====================

``epics::pvData::Field`` is the base class of the introspection (type)
classes, such as ``Scalar``, ``ScalarArray``, ``Structure``, ``StructureArray``,
``Union`` and ``UnionArray``. ``getType()`` tells you which one a field is,
``getID()`` returns its type identifier, and ``build()`` creates a data field of
that type.

.. doxygenclass:: epics::pvData::Field
   :project: EPICS_BASE
   :members:
   :no-link:
