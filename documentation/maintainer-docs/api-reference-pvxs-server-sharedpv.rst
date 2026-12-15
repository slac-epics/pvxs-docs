.. _maintainer_api_reference_pvxs_server_sharedpv:

pvxs::server::SharedPV
======================

``pvxs::server::SharedPV`` is a single data value that many clients can reach
through a ``Server``. ``open()`` sets its type and initial value, ``post()``
updates it and notifies subscribers, and ``close()`` disconnects every client.
``onPut()`` and ``onRPC()`` handle client requests: ``buildMailbox()`` creates
a ``SharedPV`` that posts every PUT, and ``buildReadonly()`` one that rejects
them.

.. doxygenstruct:: pvxs::server::SharedPV
   :members:
   :no-link:
