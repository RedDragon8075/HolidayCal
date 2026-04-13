"""
Docstring for Objects.GSheetDoc
    Contains the class definition that supports updating an existing Google Sheets document using a combination of the GSpread library and the Google Sheets API

Contents:
    Classes:
        GSheetDoc is an object that wraps around the Python GSpread library and the Google Sheets API.
"""
import os
from dataclasses import dataclass, field
from pathlib import Path
import logging
import re
import gspread
from gspread.spreadsheet import Spreadsheet
from gspread.worksheet import Worksheet
from gspread.utils import ValueInputOption, rowcol_to_a1
from Objects.JSONHandler import JSONHandler

@dataclass
class GSheetDoc:
    GSheetLogger: logging.Logger
    gsName: str = field(default_factory=str)
    gsClient: gspread.Client = field(default=None) # type: ignore
    gsDoc: Spreadsheet = field(default=None) # type: ignore

    def _authorize_GSClient(self):
        """
        _authorize_GSClient validates that the person running this app has the service account properly configured as an environment variable. If properly configured, the service account is activated for use with the Google Workspace APIs.
        """
        gsScopes = [
            'https://www.googleapis.com/auth/spreadsheets',
            'https://www.googleapis.com/auth/drive'
        ]
        try:
            # Extract the value of the GAPI_CREDS environment variable 
            credentialsFile = os.environ['GWAPI_CREDS']
            # Validate the service account credentials for both the gspread library & the Google Workspace APIs
            self.gsClient = gspread.service_account(filename=credentialsFile, scopes=gsScopes)
            # Authorize the SA for use with the gsspread library
            # self.gsClient = gspread.authorize(self.gsCredentials)
        except KeyError as TheirException:
            self.GSheetLogger.error(f'GWAPI_CREDS environment variable not configured or not found. Exception: {TheirException}')
            raise TheirException from None
        except Exception as TheirException:
            self.GSheetLogger.error(f'Unexpected error occurred trying to authenticate with the Google Sheets API: {TheirException}')
            raise TheirException from None

    def __init__(self, GSheetCfgPath: Path=None, SheetTitle: str=None): # type: ignore
        """
        Docstring GSheetDoc.__init__() method:

            * Establishes a logger for this class
            * Executes Google Workspace authentication using a service account to enable use of both the gspread library and the Google Sheets+Drive APIs.
            * Stores the "Title" string of the Google Sheets document.
            * Invokes a search for the document to validate the title and that the user executing this application permission to access it.
        """
        # Initialize the logger for this class
        self.GSheetLogger = logging.getLogger(self.__class__.__name__)

        if SheetTitle:
            self.gsName = SheetTitle
        else:
            # Load JSON metadata that describes the Google Sheets document to update. The metadata describes the configuration of different parts of the document.
            self.GSheetMetadata: dict = JSONHandler(GSheetCfgPath).load()
            self.GSheetLogger.debug(f'GSheetDocMetadata.json content: {self.GSheetMetadata}')

            # Extract the Google Sheets document title from the loaded JSON metadata
            self.gsName = self.GSheetMetadata.get('Title', "")
            if not self.gsName:
                raise ValueError(f'Google Sheets document title not found in {GSheetCfgPath}.') from None

        # Establish authorization to use Google Sheets services, if not already authorized
        if self.gsClient is None:
            self._authorize_GSClient()

        try:
        # Search for and open the Google Sheets document, if not already open
            if not self.gsDoc:
                self.gsDoc = self.gsClient.open(self.gsName)
        except Exception as TheirException:
            self.GSheetLogger.error(f'Unable to open Google Sheets document with title = [{self.gsName}]. Check that the Service Account has permissions for editing the document. Exception: {TheirException}')
            raise TheirException from None
        
    def getWorksheet(self, SheetName: str):
        try:
            return self.getWorksheet(SheetName)
        except Exception as TheirException:
            self.GSheetLogger.error(f'Error encountered trying to get worksheet. Sheet: {SheetName}')
            raise TheirException from None

    def getSheetRecValues(self, SheetName: str, SheetRange: str = None) -> list[dict]: # type: ignore
        """
        """
        SourceWorksheet = self.gsDoc.worksheet(SheetName)
        if SheetRange:
            SheetRows = SourceWorksheet.get(SheetRange)
            FieldNames = SheetRows[0]
            return [dict(zip(FieldNames, RowData)) for RowData in SheetRows[1:]]
        return SourceWorksheet.get_all_records()

    def getSheetData(self, SheetName: str, SheetRange: str = None) -> list: # type: ignore
        SourceWorksheet = self.gsDoc.worksheet(SheetName)
        return SourceWorksheet.get_all_values(SheetRange)
