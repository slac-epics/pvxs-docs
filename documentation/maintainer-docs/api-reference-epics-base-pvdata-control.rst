.. _maintainer_api_reference_epics_base_pvdata_control:

epics::pvData::Control
======================

``epics::pvData::Control`` holds the values of a control structure:
``limitLow``, ``limitHigh`` and ``minStep``. Use it with ``PVControl`` to copy
those values to and from the ``control`` field of a ``PVStructure``.

.. doxygenclass:: epics::pvData::Control
   :project: EPICS_BASE
   :members:
   :no-link:
