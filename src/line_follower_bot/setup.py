import os
from glob import glob
from setuptools import setup

package_name = 'line_follower_bot'

setup(
    name=package_name,
    version='0.0.0',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        
        # --- This is the fix that copies all your files ---
        # 1. Launch files
        (os.path.join('share', package_name, 'launch'), glob(os.path.join('launch', '*launch.py'))),
        
        # 2. Description (URDF/XACRO) files
        (os.path.join('share', package_name, 'description'), glob(os.path.join('description', '*'))),
        
        # 3. Config (YAML) files
        (os.path.join('share', package_name, 'config'), glob(os.path.join('config', '*.yaml'))),
        
        # 4. Worlds (SDF) files
        (os.path.join('share', package_name, 'worlds'), glob(os.path.join('worlds', '*.sdf'))),
        
        # 5. The AE Report (for submission)
        (os.path.join('share', package_name), glob('AE_Report.md')),
        # --- End of fix ---
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Your Name',
    maintainer_email='you@example.com',
    description='Hackathon line follower bot',
    license='TODO: License declaration',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'line_follower = line_follower_bot.line_follower_node:main'
        ],
    },
)

