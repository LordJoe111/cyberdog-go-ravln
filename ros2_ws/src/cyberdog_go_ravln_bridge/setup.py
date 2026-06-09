from setuptools import setup

package_name = "cyberdog_go_ravln_bridge"

setup(
    name=package_name,
    version="0.1.0",
    packages=[package_name],
    data_files=[
        ("share/ament_index/resource_index/packages", ["resource/" + package_name]),
        ("share/" + package_name, ["package.xml"]),
        ("share/" + package_name + "/launch", ["launch/bridge.launch.py"]),
        ("share/" + package_name + "/config", ["config/cyberdog2_topics.yaml"]),
    ],
    install_requires=["setuptools"],
    zip_safe=True,
    maintainer="GO-RAVLN contributors",
    maintainer_email="maintainers@example.com",
    description="CyberDog GO-RAVLN ROS 2 bridge",
    license="MIT",
    entry_points={
        "console_scripts": [
            "bridge_node = cyberdog_go_ravln_bridge.bridge_node:main",
        ],
    },
)

