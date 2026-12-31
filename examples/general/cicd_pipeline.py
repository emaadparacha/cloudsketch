"""A delivery pipeline from commit to production, as a flow diagram."""
from cloudsketch import Diagram


def build():
    d = Diagram("CI/CD Delivery Pipeline")

    dev = d.block("Developer", "Opens Pull Request", 0, 40, category="external")
    ci = d.row([("Git Repository", "Branch Protection"), ("Build", "Compile, Unit Tests"),
                ("Security Scans", "Dependencies, Secrets"), ("Artefact Registry", "Signed Images")],
               x=270, y=40, gap=60)
    ci[0].category, ci[1].category, ci[2].category, ci[3].category = "platform", "compute", "security", "data"
    cd = d.row([("Deploy to Staging", "Infrastructure as Code"), ("Integration Tests", "End to End"),
                ("Approval Gate", "Change Record"), ("Deploy to Production", "Progressive Rollout")],
               x=270, y=250, gap=60, category="compute")
    cd[2].category = "security"
    watch = d.block("Monitoring", "Errors, Latency, Rollback", 1300, 250, category="platform")

    d.frame("Continuous Integration", ci, pad=30)
    d.frame("Continuous Delivery", cd, pad=30)

    d.chain(dev, *ci)
    d.arrow(ci[3].bottom, (ci[3].center[0], 165), (cd[0].center[0], 165), cd[0].top)
    d.chain(*cd, watch)
    d.arrow(watch.top, (watch.center[0], 71), (ci[3].x + ci[3].w + 30, 71), label="Feedback", flow="async")
    return d


if __name__ == "__main__":
    diagram = build()
    diagram.save("cicd_pipeline.png")
    diagram.save_drawio("cicd_pipeline.drawio")
