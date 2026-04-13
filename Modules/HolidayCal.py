"""
"""
import logging
import logging.handlers
from pathlib import Path
from pprint import pformat
from Objects.GSheetDoc import GSheetDoc
from Objects.JSONHandler import JSONHandler

HolidayCfgPath: Path = Path("Config/HolidayCalCfg.json").resolve()

def main():
    HolidayLogger: logging.Logger = initLogger('Main')
    HolidayLogger.setLevel(logging.INFO)

    CalendarMetadata = JSONHandler(HolidayCfgPath).load()
    FieldNames: list[str] = CalendarMetadata.get('FieldNames', [])
    if not FieldNames:
        HolidayLogger.error(f'Calendar Fieldnames not configured in metadata. Metadata File: {HolidayCfgPath}')
        raise KeyError from None

    for currEntity, currConfig in CalendarMetadata['Entities'].items():
        gsDocName:str = currConfig.get('DocTitle', None)
        if not gsDocName:
            HolidayLogger.error(f'Google Sheets Document Title not configured in metadata. Metadata File: {HolidayCfgPath}')
            raise KeyError from None
        HolidayLogger.info(f'Fetching holiday data for: {currEntity} from {gsDocName}')
        CalendarDoc = GSheetDoc(SheetTitle=gsDocName)
        for currCountry, FilterList in currConfig['Countries'].items():
            HolidayEntries = getAllHolidays(CalendarDoc, currCountry, FieldNames, FilterList)
            HolidayLogger.info(f'Successfully fetched holidays for {currCountry}:')
            HolidayLogger.debug(f'\n{pformat(HolidayEntries)}')
            # Load the Holiday Entries into a calendar

def initLogger(LoggerName: str=None) -> logging.Logger: #type: ignore
    RotatingFileHandler = logging.handlers.RotatingFileHandler(
        Path('Logs/CalendarList.log').resolve(),
        maxBytes=(8*1024**2), # Rotate log file when it reaches 8MB in size
        backupCount=4
    )
    RotatingFileHandler.setLevel(logging.DEBUG) # Set file handler's log level to lowest possible so that messages will get written to file depending on on the log level of the logger used to send the message
    LogHandlers: list = [RotatingFileHandler]

    # Set basic logger configuration with the log level from the command line and the file handler if it was initialized
    logging.basicConfig(
        level=logging.INFO, # Set the minimum level to log based on the command line argument
        format='%(asctime)s | %(name)-8s | %(levelname)-8s-> %(message)s',
        datefmt='%Y-%m-%d %H:%M %Z',
        handlers=LogHandlers
    )
    return logging.getLogger(LoggerName)

def getAllHolidays(CalendrDoc: GSheetDoc, SheetName:str, FieldNames: list[str], HolidayFilters: list[str]) -> list[dict]:
    """
    """
    # Fetch all the data values from the requested worksheet
    RawData: list = CalendrDoc.getSheetData(SheetName)
    ExpectedCols = len(FieldNames)
    return [
        dict(zip(FieldNames, currRow))
        for currRow in RawData[1:] 
        if len(currRow) == ExpectedCols 
        and sum(1 for currCell in currRow if currCell.strip()) > 1
        and (not HolidayFilters or any(FilterString in currRow[0] for FilterString in HolidayFilters))
    ]

if __name__ == "__main__":
    main()