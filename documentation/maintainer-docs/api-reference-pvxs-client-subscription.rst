.. _maintainer_api_reference_pvxs_client_subscription:

pvxs::client::Subscription
==========================

``pvxs::client::Subscription`` is the handle that ``MonitorBuilder::exec()``
returns. Take updates with ``pop()``, usually from the ``event()`` callback: it
returns an empty ``Value`` when the queue is empty, and throws for queued
connection events and errors. ``pause()`` and ``resume()`` ask the server to
stop and restart updates, and ``stats()`` reports on the queue. Releasing the
last reference that ``exec()`` returned cancels the subscription.

.. doxygenstruct:: pvxs::client::Subscription
   :members:
   :no-link:
