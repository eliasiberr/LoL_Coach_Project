import { getCurrentHabitState, type CurrentHabitState } from "./current-habit-data";

export type CurrentHabitPageState = CurrentHabitState;

export const getCurrentHabitPageState = getCurrentHabitState;
