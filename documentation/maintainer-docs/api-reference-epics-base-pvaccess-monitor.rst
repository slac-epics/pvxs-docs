.. _maintainer_api_reference_epics_base_pvaccess_monitor:

epics::pvAccess::Monitor
========================

``epics::pvAccess::Monitor`` is the subscription that
``Channel::createMonitor()`` returns. ``start()`` and ``stop()`` control it,
``poll()`` takes the next ``MonitorElement`` from its queue or returns null
when the queue is empty, and ``release()`` returns each element you polled.
``MonitorElement::Ref`` does the polling and releasing for you.

.. doxygenclass:: epics::pvAccess::Monitor
   :project: EPICS_BASE
   :members:
   :no-link:
