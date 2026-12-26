import {
  Component,
  Input
} from '@angular/core';

import {
  CommonModule
} from '@angular/common';
import { MatCardModule } from '@angular/material/card';
import { MatButtonModule } from '@angular/material/button';

@Component({
  selector:
    'app-impact-analysis',

  standalone: true,

  imports: [
    CommonModule,MatCardModule,
    MatButtonModule
  ],

  templateUrl:
    './impact-analysis.component.html'
})
export class ImpactAnalysisComponent {

  @Input()
  analysis = '';
}