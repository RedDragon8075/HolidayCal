"""
Module: Objects.JSONHandler
    Contains the class definitions that represents a JSON structure.

Contents:

"""
from pathlib import Path
import logging
import json
from pprint import pformat

class JSONHandler:
    """
    """
    def __init__(self, InMetadataFPath: Path):
        self.JSONLogger = logging.getLogger(self.__class__.__name__)
        self.MetadataFPath = InMetadataFPath

    def load(self) -> dict:
        try:
            with open(self.MetadataFPath, mode='r', newline='') as MetadataFile:
                Metadata: dict = json.load(MetadataFile)
            self.JSONLogger.debug(f'Successfully loaded JSON file: {self.MetadataFPath}')
            self.JSONLogger.debug(f'JSON= {pformat(Metadata)}')
            return Metadata
        except Exception as TheirException:
            self.JSONLogger.error(f'Unable to load JSON file: {self.MetadataFPath}.')
            raise TheirException from None