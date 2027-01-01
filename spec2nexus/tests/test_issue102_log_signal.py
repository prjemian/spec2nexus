"""Choosing a signal scale for specplot (issue #102)."""

import sys
from unittest.mock import Mock

import pytest

from .. import specplot
from ._core import file_from_examples
from ._core import file_from_tests


@pytest.mark.parametrize(
    "filename,scan,options,expected",
    [
        (file_from_examples("APS_spec_data.dat"), "2", [], False),
        (file_from_examples("APS_spec_data.dat"), "2", ["-L"], True),
        (file_from_examples("33bm_spec.dat"), "14", ["--log-signal"], True),
        (file_from_tests("issue64_data.txt"), "50", ["-L"], False),
        (file_from_tests("issue82_data.txt"), "17", ["-L"], True),
    ],
)
def test_signal_scale(monkeypatch, tmp_path, filename, scan, options, expected):
    """Use the signal selected by the plotter, including a one-line mesh."""
    draw = Mock()
    monkeypatch.setattr(specplot.charts, "xy_plot", draw)
    output = tmp_path / "scan.png"
    monkeypatch.setattr(sys, "argv", ["specplot", *options, filename, scan, str(output)])
    specplot.main()
    draw.assert_called_once()
    assert draw.call_args.kwargs["ylog"] is expected
    assert not draw.call_args.kwargs["xlog"]


def test_mesh_image(monkeypatch, tmp_path):
    """A 2-D mesh has a motor on its Y axis, not the signal."""
    draw = Mock()
    monkeypatch.setattr(specplot.charts, "make_png", draw)
    filename = file_from_examples("33id_spec.dat")
    monkeypatch.setattr(sys, "argv", ["specplot", "-L", filename, "22", str(tmp_path / "mesh.png")])
    specplot.main()
    draw.assert_called_once()
    assert not draw.call_args.kwargs["log_image"]


def test_reused_plotter(monkeypatch, tmp_path):
    """Re-evaluate every point on each scan without changing the manual setting."""
    draw = Mock()
    monkeypatch.setattr(specplot.charts, "xy_plot", draw)
    scan = specplot.openSpecFile(file_from_examples("APS_spec_data.dat")).getScan(2)
    plotter = specplot.LinePlotter()
    output = tmp_path / "scan.png"
    for sample, expected in [(1, True), (0, False), (-1, False), (float("nan"), False), (float("inf"), False)]:
        draw.reset_mock()
        scan.data[scan.column_last][1] = sample
        plotter.plot_scan(scan, output, log_signal=True)
        assert plotter.log_signal_requested()
        draw.assert_called_once()
        assert draw.call_args.kwargs["ylog"] is expected

    scan.data[scan.column_last][1] = 1
    plotter.plot_scan(scan, output)
    assert not plotter.log_signal_requested()
    assert not draw.call_args.kwargs["ylog"]


def test_change_scale_on_existing_plot(monkeypatch, tmp_path):
    """Switch scales in both directions without touching the SPEC file."""
    draw = Mock()
    monkeypatch.setattr(specplot.charts, "xy_plot", draw)
    output = tmp_path / "scan.png"
    output.touch()
    filename = file_from_examples("APS_spec_data.dat")
    for options in (["-L"], []):
        monkeypatch.setattr(sys, "argv", ["specplot", *options, filename, "2", str(output)])
        specplot.main()
    assert [call.kwargs["ylog"] for call in draw.call_args_list] == [True, False]


def test_library_options(monkeypatch, tmp_path):
    """The library keeps its timestamp check and explicit Y scale."""
    draw = Mock()
    monkeypatch.setattr(specplot.charts, "xy_plot", draw)
    scan = specplot.openSpecFile(file_from_examples("APS_spec_data.dat")).getScan(2)
    plotter = specplot.LinePlotter()
    plotter.set_y_log(False)
    output = tmp_path / "scan.png"
    output.touch()
    plotter.plot_scan(scan, output, log_signal=True)
    draw.assert_not_called()
    plotter.plot_scan(scan, output, log_signal=True, force=True)
    draw.assert_called_once()
    assert not draw.call_args.kwargs["ylog"]


def test_preserve_input(monkeypatch, tmp_path):
    """Refreshing a plot must not overwrite the SPEC file itself."""
    filename = tmp_path / "data.dat"
    filename.write_text("data")
    monkeypatch.setattr(sys, "argv", ["specplot", "-L", str(filename), "2", str(filename)])
    with pytest.raises(SystemExit) as exc:
        specplot.main()
    assert exc.value.code == 2
    assert filename.read_text() == "data"
