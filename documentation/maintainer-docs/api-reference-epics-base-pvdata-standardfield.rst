.. _maintainer_api_reference_epics_base_pvdata_standardfield:

epics::pvData::StandardField
============================

``epics::pvData::StandardField`` is a single instance, from
``getStandardField()``, that creates the introspection structures of standard
fields: a ``value`` field with the properties you name (``alarm``,
``timeStamp``, ``display``, ``control``, ``valueAlarm``), such as the
``epics:nt/NTScalar:1.0`` structure that ``scalar()`` returns, and the
property structures themselves.

.. doxygenclass:: epics::pvData::StandardField
   :project: EPICS_BASE
   :members:
   :no-link:
