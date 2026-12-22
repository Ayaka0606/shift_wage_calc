# SPDX-FileCopyrightText: 2026 Ayaka Wakida
# SPDX-License-Identifier: BSD-3-Clause

from setuptools import find_packages, setup

package_name = 'shift_wage_calc'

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
    maintainer='Ayaka Wakida',
    maintainer_email='s25c1129gd@chibatech.ac.jp',
    description='Calculate part-time shift wages',
    license='BSD-3-Clause',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            'wage_calculator = shift_wage_calc.wage_calculator:main',
        ],
    },
)

