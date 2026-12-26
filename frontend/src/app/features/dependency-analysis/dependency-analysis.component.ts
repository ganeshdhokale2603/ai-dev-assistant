import {
  Component,
  Input
} from '@angular/core';

import {
  CommonModule
} from '@angular/common';
import { MatButtonModule } from '@angular/material/button';
import { MatCardModule } from '@angular/material/card';

@Component({
  selector:
    'app-dependency-analysis',

  standalone: true,

  imports: [
    CommonModule,MatCardModule,
    MatButtonModule
  ],

  templateUrl:
    './dependency-analysis.component.html'
})
export class DependencyAnalysisComponent {

  @Input()
  analysis = '';
}