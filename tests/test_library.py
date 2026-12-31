"""Unit tests for the library itself."""
import matplotlib
import pytest

matplotlib.use("Agg")

from cloudsketch import PROVIDERS, SERVICES, Diagram, roles, service_name  # noqa: E402


def test_invalid_arguments_are_rejected():
    d = Diagram()
    with pytest.raises(ValueError):
        d.block("x", category="nope")
    with pytest.raises(ValueError):
        d.container("x", 0, 0, 10, 10, level="nope")
    with pytest.raises(ValueError):
        d.arrow((0, 0))
    with pytest.raises(ValueError):
        Diagram(provider="nope")
    with pytest.raises(KeyError):
        service_name("nope")


def test_catalogue_covers_every_provider():
    providers = [p for p in PROVIDERS if p]
    for role in roles():
        category, generic, names = SERVICES[role]
        assert generic
        assert sorted(names) == sorted(providers), role


def test_service_uses_provider_name_and_category():
    assert Diagram(provider="gcp").service("kubernetes").title == "GKE"
    generic = Diagram().service("kubernetes")
    assert generic.title == "Kubernetes Cluster" and generic.category == "compute"


def test_level_aliases():
    d = Diagram()
    assert d.container("x", 0, 0, 10, 10, level="subscription").level == "account"
    assert d.container("x", 0, 0, 10, 10, level="vnet").level == "vpc"


def test_connect_picks_sides_and_routes():
    d = Diagram()
    a = d.block("a", x=0, y=0)
    right = d.block("b", x=300, y=0)
    below = d.block("c", x=0, y=200)
    offset = d.block("d", x=300, y=200)
    assert d.connect(a, right).points == [a.right, right.left]
    assert d.connect(a, below).points == [a.bottom, below.top]
    assert len(d.connect(a, offset).points) == 4      # right-angle route


def test_frame_wraps_its_boxes():
    d = Diagram()
    boxes = d.row(["a", "b", "c"], x=100, y=50)
    f = d.frame("group", boxes, pad=20)
    assert (f.x, f.y) == (80, 30)
    assert f.x + f.w == boxes[-1].x + boxes[-1].w + 20
