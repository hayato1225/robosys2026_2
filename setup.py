# SPDX-FileCopyrightText: 2026 TSUKADA HAYATO
# SPDX-License-Identifier: BSD-3-Clause

from setuptools import find_packages, setup

package_name = 'robosys2026_2'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='hayato',
    maintainer_email='s25c1067nk@chibatech.ac.jp',
    description='ROS 2 package to calculate statistics of sensor values',
    license='BSD-3-Clause',
    entry_points={
        'console_scripts': [
            'sensor_stats = robosys2026_2.status:main',
        ],
    },
)
