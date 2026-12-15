.. _maintainer_api_reference_epics_base_pvdata_status:

epics::pvData::Status
=====================

``epics::pvData::Status`` is the result of an operation: a type
(``STATUSTYPE_OK``, ``STATUSTYPE_WARNING``, ``STATUSTYPE_ERROR`` or
``STATUSTYPE_FATAL``), a message and an optional stack dump. ``isSuccess()``
is true for OK and WARNING, ``isOK()`` only for OK.

.. doxygenclass:: epics::pvData::Status
   :project: EPICS_BASE
   :members:
   :no-link:
