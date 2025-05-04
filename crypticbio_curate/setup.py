import os
from setuptools import setup, find_packages

# Read the requirements from the requirement.txt file
with open('requirements.txt') as f:
    requirements = f.read().splitlines()

this_dir = os.path.abspath(os.path.dirname(__file__))
readme_path = os.path.join(this_dir, "README.md")

if os.path.exists(readme_path):
    with open(readme_path, encoding="utf-8") as f:
        long_description = f.read()
else:
    long_description = "CrypticBio curation piepline"

setup(
    name="crypticbio_curate_pipeline",
    version="0.1.0",
    packages=find_packages(),
    entry_points={
        "console_scripts": [
            "crypticbio_curate=crypticbio_curate.main:main"
        ],
    },
    author='Georgiana Manolache',
    author_email='g.manolache@fontys.com',
    description='A library to load cryptic species metadata from Hugging Face and download associated images',
    long_description=long_description,
    long_description_content_type="text/markdown",
    license="MIT",
    python_requires=">=3.8",
    include_package_data=True,
    install_requires=requirements
)

