import { Component, Input } from '@angular/core';
import { CommonModule } from '@angular/common';

import { MatCardModule } from '@angular/material/card';


@Component({
  selector: 'app-regression-summary',
  standalone: true,
  imports: [
    CommonModule,
    MatCardModule
  ],
  templateUrl: './regression-summary.component.html',
  styleUrls: ['./regression-summary.component.scss']
})
export class RegressionSummaryComponent {

  @Input()
  summary = '';

  copy(): void {

    navigator.clipboard.writeText(
      this.summary
    );
  }

}