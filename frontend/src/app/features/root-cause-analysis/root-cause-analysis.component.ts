import { Component, Input } from '@angular/core';
import { CommonModule } from '@angular/common';

import {
  MatCardModule
} from '@angular/material/card';


@Component({
  selector:
    'app-root-cause-analysis',

  standalone: true,

  imports: [
    CommonModule,
    MatCardModule
  ],

  templateUrl:
    './root-cause-analysis.component.html'
})
export class RootCauseAnalysisComponent {

  @Input()
  analysis = '';
}