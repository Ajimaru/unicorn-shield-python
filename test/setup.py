#!/usr/bin/env python

from setuptools import setup


def read(path):
    with open(path, encoding='utf-8') as f:
        return f.read()


setup(
    name            = 'Unicorn Hat',
    version         = '1.0.0',
    author          = 'Philip Howard',
    author_email    = 'phil@pimoroni.com',
    url             = '',
    description     = """Python library for Unicorn HAT""",
    long_description=read('README.txt') + read('CHANGELOG.txt'),
    py_modules      = [ 'UnicornHat' ]
)
