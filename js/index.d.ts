export interface ClockChange { at: Date; /** minutes from UTC */ before: number; /** minutes from UTC */ after: number }
export interface Holiday { /** such as 2027-01-01 */ date: string; name: string; /** the date follows the moon and can move by a day */ canMove: boolean }
export interface WorkingHoursOptions { /** hour of the day, 9 if left out */ start?: number; /** hour of the day, 18 if left out */ end?: number; /** two-letter ISO codes, to count public holidays as days off */ countries?: [string?, string?]; /** days off each week, Sunday is 0 */ weekend?: number[] }
/** Every IANA time zone name in the data. */
export function timeZones(): string[];
/** Minutes from UTC at a moment (now, if left out). */
export function utcOffset(zone: string, when?: Date | number): number;
/** Hours that b is ahead of a. Negative when b is behind. */
export function difference(a: string, b: string, when?: Date | number): number;
/** When the clocks change in a time zone. */
export function clockChanges(zone: string, year?: number): ClockChange[];
/** The next clock change after a moment, or null when the zone keeps one time. */
export function nextClockChange(zone: string, when?: Date | number): ClockChange | null;
/** National public holidays of a country, by its two-letter ISO code. */
export function publicHolidays(country: string, year?: number): Holiday[];
/** True when the day (such as "2027-01-01") is a national public holiday. */
export function isHoliday(country: string, day: string): boolean;
/** Hours of the day in a when both places are at work. */
export function sharedWorkingHours(a: string, b: string, day: string, options?: WorkingHoursOptions): { start: Date; end: Date }[];
