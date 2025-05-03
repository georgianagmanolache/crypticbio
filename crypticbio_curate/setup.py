from setuptools import setup, find_packages

# Read the requirements from the requirement.txt file
with open('requirement.txt') as f:
    requirements = f.read().splitlines()

setup(
    name="crypticbio-curate",
    version="0.1.0",
    packages=find_packages(),
    install_requires=[
        "datasets>=2.18.0",
        "pandas>=1.5.0",
        "pyarrow>=10.0.0",
        "tqdm",
        "aiohttp",
        "pyyaml"
    ],
    entry_points={
        "console_scripts": [
            "crypticbio-curate=crypticbio_curate.main:main"
        ],
    },
    author='Georgiana Manolache',
    author_email='g.manolache@fontys.com',
    description='A library to load cryptic species metadata from Hugging Face and download associated images',
    long_description=open("README.md").read(),
    long_description_content_type="text/markdown",
    license="MIT",
    python_requires=">=3.8",
    include_package_data=True,
    install_requires=requirements
)

