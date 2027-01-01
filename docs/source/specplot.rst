.. _specplot:

specplot
########

Read a SPEC data file and plot a thumbnail image.

This code can be called as a standalone program or it can be
imported into another program and called as a subroutine,  
as shown in the :ref:`specplot_gallery` program.

The standard representation of a SPEC scan is a line plot of the
last data column *versus* the first data column.  Any SPEC macro
which name ends with `scan` ([#]_) will be plotted as a line plot.

A special case SPEC scan macro is the `hklscan` where one of the
three reciprocal space axes is scanned while the other two remain
constant.  A special handler (:ref:`custom.hklscan.specplot`)
is provided to pick properly the scanned 
axis (not always the first column) for representation as a line plot.

Some SPEC macros scan two positioners over a grid to collect a
2-D image one pixel at a time.  These scans are represented as
color-mapped images where the first two columns are the vertical 
and horizontal axes and the image is color-mapped to intensity.  
Any SPEC macro which name ends with `mesh` will be plotted as 
an image plot.

.. [#] `scan`: any scan where the last four letters converted 
   to lower case match `scan`, 
   such as `ascan`, `a2scan`, `Escan`,
   `tscan`, `uascan`, `FlyScan`, `unusual_custom_user_scan`, ...

Different handling can be customized for scan macros, as described in 
:ref:`how_to_write_custom_scan_macro_handling`.

How to use *specplot*
*********************

Plot a scan from one of the sample data files supplied with *spec2nexus*::

    user@host ~$ specplot spec2nexus/data/APS_spec_data.dat 2 specplot.png

.. figure:: img/specplot.png
   :width: 95%
   
   Plot of scan #2 from example data file *APS_spec_data.dat*.

To request a logarithmic signal axis, use ``-L`` or ``--log-signal``::

    user@host ~$ specplot -L spec2nexus/data/APS_spec_data.dat 2 log.png

The default is linear.  For a line plot, including an ``hklscan`` or a
single row of a mesh, the Y axis switches to log only if **every** signal
value is positive and finite.  Otherwise the axis stays linear so no
points are dropped.  This option does not change 2-D images.

The command redraws the plot even when the output file is newer than the
data, so you can switch scales using the same filename.  When calling
``plotter.plot_scan(scan, filename, log_signal=True)`` from Python, pass
``force=True`` to redraw an existing plot.  An explicit ``set_y_log()``
setting takes precedence over automatic selection.

Usage
*****

::

   user@host ~$ specplot
   usage: specplot [-h] [-L] specFile scan_number plotFile

Help
****

::

   user@host ~$ specplot -h
   usage: specplot [-h] [-L] specFile scan_number plotFile
   
   read a SPEC data file and plot scan n
   
   positional arguments:
     specFile     SPEC data file name
     scan_number  scan number in SPEC file
     plotFile     output plot file name
   
   optional arguments:
     -h, --help        show this help message and exit
     -L, --log-signal  use a log Y axis for line plots if all signal values are
                       positive and finite



source code documentation
=========================

.. automodule:: spec2nexus.specplot
    :members: 
    :synopsis: read a SPEC data file and plot a thumbnail image
